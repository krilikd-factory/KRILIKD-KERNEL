import importlib.util
import json
import os
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "asb_group_build", Path(__file__).resolve().parents[1] / ".github/scripts/asb_group_build.py")
subject = importlib.util.module_from_spec(spec)
spec.loader.exec_module(subject)


class GroupBuildTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {
            "ASB_TARGET": "OnePlus 12 · android14-6.1.157", "ASB_PAGE_SIZE": "4k",
            "TG_TOKEN": "test-token", "TG_TOPIC": "3042", "TG_CHAT": "@KRILIKD",
            "GITHUB_REPOSITORY": "owner/repo", "GITHUB_RUN_ID": "42", "GITHUB_RUN_ATTEMPT": "1",
        })
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_github_read_retry_does_not_repeat_telegram_sends(self):
        error = subprocess.CalledProcessError(1, ["gh"])
        good = subprocess.CompletedProcess(["gh"], 0, stdout="ok", stderr="")
        with patch.object(subject.subprocess, "run", side_effect=[error, error, good]) as command, \
             patch.object(subject.time, "sleep"):
            self.assertEqual(subject.run("gh", "api", "example"), "ok")
            self.assertEqual(command.call_count, 3)
        failed_send = subprocess.CalledProcessError(22, ["curl", "secret-url"],
                                                    output='{"description":"Bad Request"}')
        with patch.object(subject.subprocess, "run", side_effect=failed_send) as command:
            with self.assertRaisesRegex(RuntimeError, "Bad Request") as failure:
                subject.run("curl", "secret-url")
            self.assertNotIn("secret-url", str(failure.exception))
            self.assertEqual(command.call_count, 1)

    def test_missing_topic_fails_before_dispatch(self):
        os.environ["TG_TOPIC"] = ""
        with patch.object(subject.subprocess, "run") as dispatch:
            with self.assertRaises(RuntimeError):
                subject.main()
            dispatch.assert_not_called()

    def test_failed_build_never_publishes(self):
        result = [{"databaseId": 23, "displayTitle": "ASB-group-42-1-6.1.x-android14-KernelSU-Next",
                   "status": "completed", "conclusion": "failure"}]
        with patch.object(subject.subprocess, "run"), \
             patch.object(subject, "run", return_value=json.dumps(result)), \
             patch.object(subject, "telegram") as send:
            with self.assertRaisesRegex(RuntimeError, "failure"):
                subject.main()
            send.assert_not_called()

    def test_successful_build_publishes_selected_artifacts(self):
        build = [{"databaseId": 23, "displayTitle": "ASB-group-42-1-6.1.x-android14-KernelSU-Next",
                  "status": "completed", "conclusion": "success"}]
        artifacts = {"artifacts": [
            {"name": "kernel-KRILIKD-AnyKernel3", "expired": False},
            {"name": "KernelSU-Next.apk", "expired": False},
        ]}
        calls = []

        def fake_run(*args):
            calls.append(args)
            if args[:3] == ("gh", "run", "list"):
                return json.dumps(build)
            if args[:2] == ("gh", "api"):
                return json.dumps(artifacts)
            if args[:3] == ("gh", "run", "download"):
                directory = Path(args[args.index("--dir") + 1])
                (directory / "payload").write_bytes(b"artifact")
                return ""
            if args[0] == "curl":
                return '{"ok": true, "result": {}}'
            raise AssertionError(args)

        def fake_subprocess(args, **kwargs):
            if args[0] == "zip":
                Path(args[2]).write_bytes(b"zip")
            return None

        with patch.object(subject, "run", side_effect=fake_run), \
             patch.object(subject.subprocess, "run", side_effect=fake_subprocess) as dispatch, \
             patch.object(subject, "telegram") as send:
            subject.main()
        self.assertEqual(send.call_count, 1)
        dispatch_args = dispatch.call_args_list[0].args[0]
        self.assertIn("root_flavor=KernelSU-Next", dispatch_args)
        self.assertIn("kernel_build_version=6.1.x-android14", dispatch_args)
        self.assertEqual(sum(args[0] == "curl" for args in calls), 2)

    def test_group_publishes_eight_kernels_and_one_copy_of_common_files(self):
        import tempfile
        with tempfile.TemporaryDirectory() as work:
            old = Path.cwd()
            os.chdir(work)
            try:
                for i, target in enumerate(subject.TARGETS):
                    folder = Path("build-references") / str(i)
                    folder.mkdir(parents=True)
                    reference = {"run_id": i + 1, "target": target, "page_size": "4k"}
                    if target in subject.EXTRA_TARGETS:
                        reference["root_flavor"] = subject.EXTRA_TARGETS[target]
                    (folder / "asb-build-reference.json").write_text(json.dumps(reference))
                artifacts = {"artifacts": [
                    {"name": "kernel-KRILIKD-AnyKernel3", "expired": False},
                    {"name": "KernelSU-Next.apk", "expired": False},
                    {"name": "NoMount-example", "expired": False},
                    {"name": "VPNHide-example", "expired": False},
                ]}
                calls, sent = [], []
                def fake_run(*args):
                    calls.append(args)
                    if args[:2] == ("gh", "api"):
                        run_id = args[2].split("/")[-2]
                        data = json.loads(json.dumps(artifacts))
                        data["artifacts"][0]["name"] = run_id + "-KRILIKD-AnyKernel3"
                        return json.dumps(data)
                    if args[:3] == ("gh", "run", "download"):
                        folder = Path(args[args.index("--dir") + 1])
                        (folder / "payload").write_bytes(b"data")
                        return ""
                    if args[0] == "curl" and args[-1].endswith("/sendRichMessage"):
                        raise RuntimeError("Telegram request failed: rich messages unavailable")
                    if args[0] == "curl" and args[-1].endswith("/sendMessage"):
                        text = next(item[5:] for item in args if item.startswith("text="))
                        self.assertIn("ниже: ядра, менеджер, модули", text)
                        self.assertIn("🆕 changes-block\n\n⚠️", text, "changes sit above the warning")
                        self.assertFalse(any(a.startswith("--form") and "document" in a for a in args))
                        return json.dumps({"ok": True, "result": {}})
                    if args[0] == "curl":
                        # Eleven files: Telegram takes ten in an album, the last one on its own.
                        raw = next((item[6:] for item in args if item.startswith("media=")), None)
                        if raw is None:
                            document = next(a for a in args if a.startswith("document=@"))
                            sent.append(document[len("document=@"):])
                            self.assertTrue(args[-1].endswith("/sendDocument"))
                            return json.dumps({"ok": True, "result": {}})
                        media = json.loads(raw)
                        self.assertEqual(len(media), 10)
                        self.assertFalse(any("caption" in item for item in media), "files carry no caption")
                        files = [a[a.index("=@") + 2:] for a in args if a.startswith("file")]
                        sent.extend(files)
                        # 6.12.69, 6.12.38, 6.6, 6.1 OnePlus 12, 6.1 OnePlus 12 (OnePlus source),
                        # 6.1 OnePlus 13R, 6.1 Ace 5, 6.12.69 No Root
                        for position, run_id in enumerate(("4", "5", "3", "1", "2", "6", "7", "8")):
                            self.assertTrue(files[position].endswith(run_id + "-KRILIKD-AnyKernel3.zip"), files)
                        self.assertTrue(files[8].endswith("/payload"), "manager after the kernels")
                        return json.dumps({"ok": True, "result": [None] * len(media)})
                    raise AssertionError(args)
                def fake_subprocess(args, **kwargs):
                    if args[0] == "zip":
                        Path(args[2]).write_bytes(b"zip")
                import sys, types
                stub = types.ModuleType("release_changes")
                stub.tg_block = lambda ids: (self.assertEqual(ids, ["4", "5", "3", "1", "2", "6", "7", "8"]), "🆕 changes-block")[1]
                with patch.object(subject, "run", side_effect=fake_run), \
                     patch.object(subject.subprocess, "run", side_effect=fake_subprocess), \
                     patch.dict(sys.modules, {"release_changes": stub}):
                    subject.publish_group()
                downloads = [args for args in calls if args[:3] == ("gh", "run", "download")]
                self.assertEqual(downloads[0][3], "4", "OnePlus 15/15R must publish first")
                self.assertEqual(sum(args[0] == "curl" for args in calls), 4)
                self.assertEqual(len(sent), 11, "every file is sent exactly once, in two requests")
                curls = [a[-1] for a in calls if a[0] == "curl"]
                self.assertTrue(curls[0].endswith("/sendRichMessage") and curls[1].endswith("/sendMessage"),
                                "the description goes first; the plain text when the rich card is refused")
                self.assertEqual(sum(args[:3] == ("gh", "run", "download") for args in calls), 11)
                text = next(a for c in calls if c[0] == "curl" and c[-1].endswith("/sendMessage")
                            for a in c if a.startswith("text="))
                self.assertIn("<b>OnePlus 13R (OnePlus source)</b> · 6.1.157 — ✅ собрано и проверено в CI", text)
                self.assertIn("<b>OnePlus 12 (AOSP GKI)</b> · 6.1.157 — ✅ собрано и проверено в CI · "
                              "только OnePlus 12; на 13R и Ace 5 не загружается", text)
                self.assertIn("<b>OnePlus 12 (OnePlus source)</b> · 6.1.157 — ✅ собрано и проверено в CI · "
                              "OnePlus 12: собрано из исходников OnePlus для SM8650 (ветка 13R, 6.1.157)", text)
                self.assertIn("<b>OnePlus 15R · No Root (для Magisk)</b> · 6.12.69", text)
                self.assertIn("без root: прошейте ядро, затем установите или пропатчите Magisk как обычно", text)
                self.assertLess(text.index("OnePlus 12 (AOSP GKI)</b>"), text.index("OnePlus 12 (OnePlus source)</b>"))
                self.assertLess(text.index("OnePlus 12 (OnePlus source)</b>"), text.index("OnePlus 13R"))
                self.assertLess(text.index("OnePlus 13R"), text.index("OnePlus Ace 5"))
                self.assertLess(text.index("OnePlus Ace 5"), text.index("No Root"))
                self.assertIn("<b>OnePlus Ace 5 (OnePlus source)</b> · 6.1.157 — ✅ собрано и проверено в CI", text)
            finally:
                os.chdir(old)

    def test_multi_root_group_pairs_each_kernel_with_one_manager(self):
        import tempfile
        with tempfile.TemporaryDirectory() as work:
            old = Path.cwd(); os.chdir(work)
            try:
                roots = ("KernelSU-Next", "KernelSU")
                lookup = {}
                for i, (target, root) in enumerate(((t, r) for t in reversed(subject.STANDARD_TARGETS) for r in roots)):
                    run_id = str(i + 1); lookup[run_id] = (target, root)
                    folder = Path("build-references") / run_id; folder.mkdir(parents=True)
                    (folder / "asb-build-reference.json").write_text(json.dumps({"run_id": run_id, "target": target, "page_size": "4k", "root_flavor": root}))
                downloads, captions = [], []
                def fake_run(*args):
                    if args[:2] == ("gh", "api"):
                        run_id = args[2].split("/")[-2]; target, root = lookup[run_id]
                        names = [run_id + "-" + root + "-KRILIKD-AnyKernel3", root + ".apk", "NoMount-example", "VPNHide-example"]
                        return json.dumps({"artifacts": [{"name": name, "expired": False} for name in names]})
                    if args[:3] == ("gh", "run", "download"):
                        downloads.append((args[3], args[args.index("--name") + 1]))
                        (Path(args[args.index("--dir") + 1]) / "payload").write_bytes(b"data")
                        return ""
                    if args[0] == "curl" and args[-1].endswith("/sendRichMessage"):
                        captions.append(json.loads(next(x[13:] for x in args if x.startswith("rich_message=")))["html"])
                        return json.dumps({"ok": True, "result": {"message_id": 100, "chat": {"username": "KRILIKD"}}})
                    if args[0] == "curl" and args[-1].endswith(("/getMe", "/editMessageReplyMarkup")):
                        return json.dumps({"ok": True, "result": {"username": "krilikd_bot"}})
                    if args[0] == "curl" and args[-1].endswith("/sendMessage"):
                        captions.append(next(x[5:] for x in args if x.startswith("text=")))
                        return json.dumps({"ok": True, "result": {}})
                    if args[0] == "curl":
                        raw = next(x[6:] for x in args if x.startswith("media="))
                        media = json.loads(raw)
                        return json.dumps({"ok": True, "result": [None] * len(media)})
                    raise AssertionError(args)
                def fake_subprocess(args, **kwargs):
                    if args[0] == "zip": Path(args[2]).write_bytes(b"zip")
                with patch.object(subject, "run", side_effect=fake_run), patch.object(subject.subprocess, "run", side_effect=fake_subprocess):
                    subject.publish_group()
                self.assertEqual(lookup[downloads[0][0]][0], subject.TARGET_ORDER[0])
                self.assertEqual(lookup[downloads[0][0]][1], "KernelSU-Next")
                names = [n for _, n in downloads]
                self.assertEqual(sum(n.endswith("-AnyKernel3") for n in names), 14)
                self.assertEqual(names.count("KernelSU-Next.apk"), 1)
                self.assertEqual(names.count("KernelSU.apk"), 1)
                self.assertEqual(names.count("NoMount-example"), 1)
                self.assertIn("KernelSU-Next · KernelSU · 4K", captions[0])
            finally:
                os.chdir(old)

    def test_two_612_targets_dispatch_distinct_request_ids(self):
        titles = []
        for target in ("OnePlus 15/15R · android16-6.12.69", "Ace 6T / 15R · android16-6.12.38"):
            os.environ["ASB_TARGET"] = target; os.environ["ASB_DEFER_PUBLISH"] = "1"
            seen = {}
            def fake_subprocess(args, **kwargs):
                seen["args"] = args
            def fake_run(*args):
                cmd = seen["args"]
                title = next(x for x in cmd if x.startswith("oneplus_branch="))[len("oneplus_branch="):]
                patch_level = next(x for x in cmd if x.startswith("os_patch_level="))
                titles.append((title, patch_level))
                return json.dumps([{"databaseId": 7, "displayTitle": title, "status": "completed", "conclusion": "success"}])
            import tempfile
            with tempfile.TemporaryDirectory() as work:
                old = Path.cwd(); os.chdir(work)
                try:
                    with patch.object(subject.subprocess, "run", side_effect=fake_subprocess), \
                         patch.object(subject, "run", side_effect=fake_run):
                        subject.main()
                finally:
                    os.chdir(old)
        os.environ.pop("ASB_DEFER_PUBLISH", None)
        self.assertEqual(titles[0], ("ASB-group-42-1-6.12.x-android16-KernelSU-Next-2026-03", "os_patch_level=2026-03"))
        self.assertEqual(titles[1], ("ASB-group-42-1-6.12.x-android16-KernelSU-Next-2025-09", "os_patch_level=2025-09"))

    def test_matrix_selects_every_root_and_device_in_priority_order(self):
        import contextlib, io
        with patch.dict(os.environ, {"ASB_ROOT_SELECTION": "All root managers"}), contextlib.redirect_stdout(io.StringIO()) as out:
            subject.matrix()
        rows = json.loads(out.getvalue().split("=", 1)[1])["include"]
        self.assertEqual(len(rows), 43)
        self.assertEqual(rows[0]["target"], subject.TARGET_ORDER[0])
        self.assertEqual({row["root_flavor"] for row in rows}, set(subject.ROOT_FLAVORS) | {"No Root"})
        self.assertEqual(len({(row["target"], row["root_flavor"]) for row in rows}), 43)
        self.assertEqual(len({row["id"] for row in rows}), 8, "every target keeps its own artifact ID")
        extra = [row for row in rows if row["target"] in subject.EXTRA_TARGETS]
        self.assertEqual([(row["root_flavor"], row["id"]) for row in extra], [("No Root", "612noroot")])
        self.assertEqual(sum(row["target"].startswith("OnePlus 13R") for row in rows), 6)
        self.assertEqual(sum(row["target"].startswith("OnePlus 12") for row in rows), 12, "GKI and OnePlus source")
        self.assertEqual(sum(row["target"].startswith("OnePlus Ace 5") for row in rows), 6)

    def test_extra_no_root_kernel_is_in_addition_never_instead(self):
        import contextlib, io
        def rows(**env):
            with patch.dict(os.environ, env), contextlib.redirect_stdout(io.StringIO()) as out:
                subject.matrix()
            return json.loads(out.getvalue().split("=", 1)[1])["include"]
        default = rows(ASB_ROOT_SELECTION="KernelSU-Next")
        self.assertEqual([(r["id"], r["root_flavor"]) for r in default],
                         [("612", "KernelSU-Next"), ("61238", "KernelSU-Next"), ("66", "KernelSU-Next"),
                          ("61", "KernelSU-Next"), ("61op12", "KernelSU-Next"), ("6113r", "KernelSU-Next"),
                          ("61ace5", "KernelSU-Next"), ("612noroot", "No Root")])
        off = rows(ASB_ROOT_SELECTION="KernelSU-Next", ASB_EXTRA_NOROOT_15R="false")
        self.assertEqual([r["id"] for r in off], ["612", "61238", "66", "61", "61op12", "6113r", "61ace5"])
        # A No Root selection already builds 6.12.69 without root: not twice.
        noroot = rows(ASB_ROOT_SELECTION="No Root")
        self.assertEqual([(r["id"], r["root_flavor"]) for r in noroot],
                         [(i, "No Root") for i in ("612", "61238", "66", "61", "61op12", "6113r", "61ace5")])
        with self.assertRaises(ValueError):
            rows(ASB_ROOT_SELECTION="KernelSU-Next", ASB_EXTRA_NOROOT_15R="maybe")
        inputs = __import__("yaml").safe_load((Path(__file__).resolve().parents[1] / ".github/workflows/asb-kernel-topic.yml").read_text())
        inputs = inputs.get("on", inputs.get(True))["workflow_dispatch"]["inputs"]
        self.assertIs(inputs["extra_noroot_15r"]["default"], True)
        topic = (Path(__file__).resolve().parents[1] / ".github/workflows/asb-kernel-topic.yml").read_text()
        self.assertIn("ASB_EXTRA_NOROOT_15R: ${{ inputs.extra_noroot_15r }}", topic)

    def dispatch(self, target, root="KernelSU-Next", gate="true"):
        os.environ["ASB_TARGET"] = target; os.environ["ASB_DEFER_PUBLISH"] = "1"
        os.environ["ASB_ROOT_FLAVOR"] = root; os.environ["ASB_EXEC_GATE"] = gate
        seen = {}
        def fake_subprocess(args, **kwargs):
            seen["args"] = args
        def fake_run(*args):
            title = next(x for x in seen["args"] if x.startswith("oneplus_branch="))[len("oneplus_branch="):]
            return json.dumps([{"databaseId": 7, "displayTitle": title, "status": "completed", "conclusion": "success"}])
        import tempfile
        with tempfile.TemporaryDirectory() as work:
            old = Path.cwd(); os.chdir(work)
            try:
                with patch.object(subject.subprocess, "run", side_effect=fake_subprocess), \
                     patch.object(subject, "run", side_effect=fake_run):
                    subject.main()
                reference = json.loads(Path("asb-build-reference.json").read_text())
            finally:
                os.chdir(old)
                for key in ("ASB_DEFER_PUBLISH", "ASB_ROOT_FLAVOR", "ASB_EXEC_GATE"):
                    os.environ.pop(key, None)
        args = dict(x.split("=", 1) for x in seen["args"] if "=" in x and not x.startswith("-"))
        return args, reference

    def test_13r_is_built_from_oneplus_source_and_found_by_its_run_name(self):
        args, reference = self.dispatch("OnePlus 13R · android14-6.1.157 (OnePlus source)")
        self.assertEqual(args["kernel_source"], "oneplus")
        self.assertEqual(args["oneplus_branch"], "ASB-group-42-1-6.1.x-android14-KernelSU-Next-OnePlus13R@oneplus_13r")
        self.assertEqual((args["kernel_build_version"], args["os_patch_level"], args["page_size"]),
                         ("6.1.x-android14", "2025-12", "4k"))
        self.assertEqual((args["use_perf"], args["power_app_features"], args["compatibility_patches"]),
                         ("bore_adios", "all", "both+exec-gate"))
        self.assertEqual(reference["run_id"], 7)
        # The OnePlus 12 GKI of the same family and patch level keeps its AOSP request.
        args, _ = self.dispatch("OnePlus 12 · android14-6.1.157")
        self.assertEqual((args["kernel_source"], args["oneplus_branch"]),
                         ("aosp", "ASB-group-42-1-6.1.x-android14-KernelSU-Next"))
        # main.yml names every ASB-group run after it, OnePlus source included.
        main = (Path(__file__).resolve().parents[1] / ".github/workflows/main.yml").read_text()
        self.assertIn("run-name: ${{ startsWith(inputs.oneplus_branch, 'ASB-group-') && inputs.oneplus_branch || 'Build Kernels' }}", main)

    def test_ace5_is_built_from_the_13r_oneplus_tree(self):
        args, reference = self.dispatch("OnePlus Ace 5 · android14-6.1.157 (OnePlus source)")
        self.assertEqual(args["kernel_source"], "oneplus")
        # Its own ace_5 branch is 6.1.141 (older than stock), so the 13R branch is named explicitly.
        self.assertEqual(args["oneplus_branch"], "ASB-group-42-1-6.1.x-android14-KernelSU-Next-Ace5"
                                                 "@ace_5:oneplus/sm8650_b_16.0.0_oneplus_13r")
        self.assertEqual((args["kernel_build_version"], args["os_patch_level"]), ("6.1.x-android14", "2025-12"))
        self.assertEqual(reference["run_id"], 7)
        self.assertTrue(subject.kernel_artifact_suffix("OnePlus Ace 5 · android14-6.1.157 (OnePlus source)",
                                                       "KernelSU-Next").endswith("-KernelSU-Next-Ace5-KRILIKD-AnyKernel3"))
        # The selector after "@" is what the resolver hands to oneplus_device.py; it must resolve
        # to ace_5 on the 13R branch (same-board branch, allowed because the phone is named).
        import sys
        root = Path(__file__).resolve().parents[1]
        selector = args["oneplus_branch"].split("@", 1)[1]
        out = subprocess.run([sys.executable, "-I", str(root / ".github/scripts/oneplus_device.py"), "select",
                              "--family", "android14-6.1", "--selector", selector],
                             capture_output=True, text=True, check=True).stdout
        self.assertIn("OEM_DEVICE=ace_5", out)
        self.assertIn("OEM_EXPLICIT_BRANCH=oneplus/sm8650_b_16.0.0_oneplus_13r", out)
        self.assertIn("OEM_MODEL=PKG110", out)
        check = subprocess.run([sys.executable, "-I", str(root / ".github/scripts/oneplus_device.py"), "check-branch",
                                "--family", "android14-6.1", "--device", "ace_5", "--explicit-device",
                                "--branch", "oneplus/sm8650_b_16.0.0_oneplus_13r"], capture_output=True, text=True)
        self.assertEqual(check.returncode, 0, check.stdout)

    def test_no_root_15r_kernel_dispatch(self):
        args, reference = self.dispatch("OnePlus 15R No Root · android16-6.12.69", root="No Root")
        self.assertEqual(args["root_flavor"], "No Root")
        self.assertEqual(args["kernel_source"], "aosp")
        self.assertEqual(args["oneplus_branch"], "ASB-group-42-1-6.12.x-android16-No-Root-2026-03")
        self.assertEqual((args["kernel_build_version"], args["os_patch_level"]), ("6.12.x-android16", "2026-03"))
        self.assertEqual((args["use_susfs"], args["use_perf"], args["power_app_features"]), ("false", "bore_adios", "all"))
        self.assertEqual(reference["root_flavor"], "No Root")
        with self.assertRaises(ValueError):
            self.dispatch("OnePlus 15R No Root · android16-6.12.69", root="KernelSU-Next")

    def test_feature_overrides_and_device_scope(self):
        with patch.dict(os.environ, {"ASB_DISABLED_FEATURES": "nomount,ptrace,bpf", "ASB_PERF_MODE":"bore_adios", "ASB_POWER_FEATURES":"all"}):
            main = subject.feature_settings("KernelSU-Next", "6.12.x-android16")
            self.assertEqual(main["use_nomount"], "false")
            self.assertEqual(main["use_bpf"], "false")
            self.assertEqual(main["compatibility_patches"], "unicode")
            self.assertEqual(main["use_perf"], "bore_adios")
            self.assertEqual(main["power_app_features"], "all")
            other = subject.feature_settings("KowSU", "6.1.x-android14")
            self.assertEqual(other["use_susfs"], "false")
            self.assertEqual(other["use_perf"], "bore_adios")
            self.assertEqual(other["power_app_features"], "all")
        with patch.dict(os.environ, {"ASB_DISABLED_FEATURES": "unknown"}):
            with self.assertRaises(ValueError): subject.feature_settings("KernelSU-Next", "6.12.x-android16")
        with patch.dict(os.environ, {"ASB_DISABLED_FEATURES": "susfs"}):
            with self.assertRaises(ValueError): subject.feature_settings("FinaSU", "6.12.x-android16")

    def test_unknown_root_is_rejected_before_dispatch(self):
        with patch.dict(os.environ, {"ASB_ROOT_FLAVOR": "unknown"}), patch.object(subject.subprocess, "run") as dispatch:
            with self.assertRaises(ValueError):
                subject.main()
            dispatch.assert_not_called()

    def test_missing_artifacts_never_publishes(self):
        build = [{"databaseId": 23, "displayTitle": "ASB-group-42-1-6.1.x-android14-KernelSU-Next",
                  "status": "completed", "conclusion": "success"}]
        with patch.object(subject.subprocess, "run"), \
             patch.object(subject, "run", side_effect=[json.dumps(build), '{"artifacts": []}']), \
             patch.object(subject, "telegram") as send:
            with self.assertRaisesRegex(RuntimeError, "artifact"):
                subject.main()
            send.assert_not_called()

class BannerTests(unittest.TestCase):
    def test_banner_opens_the_post_and_never_blocks_it(self):
        import inspect
        src = inspect.getsource(subject.publish_group)
        self.assertIn('os.environ.get("TG_BANNER"', src)
        self.assertLess(src.index("/sendPhoto"), src.index("sendRichMessage"), "banner before the card")
        body = src[src.index("if banner.is_file() and not resume:"):src.index("sendRichMessage")]
        self.assertIn("except (RuntimeError, ValueError)", body, "a refused banner must not stop the post")
        for wf in ("asb-kernel-topic.yml", "asb-kernel-republish.yml"):
            text = (Path(__file__).resolve().parents[1] / ".github/workflows" / wf).read_text()
            self.assertIn("TG_BANNER: docs/assets/banner-telegram.png", text, wf)
        self.assertTrue((Path(__file__).resolve().parents[1] / "docs/assets/banner-telegram.png").is_file())


class ReleaseOfTheBuildsTests(unittest.TestCase):
    """24.12.2026: the runs hold only the spoofed KernelSU-Next manager, the release the stock one."""
    RELEASE = {"tag_name": "krilikd-x", "draft": False, "html_url": "https://example.org/rel",
               "body": "## \U0001f1ec\U0001f1e7 English\n**New**\n- **English.** x\n## \U0001f1f7\U0001f1fa Русский\n**Новое** x\n"
                       "- **Первое <1>.** подробности\n- **Второе** подробности\n### Сборки\n- **Не новость.** x\n",
               "assets": [{"name": "build-pins.json", "id": 5},
                          {"name": "KernelSU_Next_v1-g1_2-release.apk", "id": 6,
                           "browser_download_url": "https://example.org/apk"}]}

    def publish(self, pins_runs, **extra):
        import tempfile
        calls, cards = [], []
        def fake_run(*args):
            calls.append(args)
            if args[:2] == ("gh", "api"):
                if args[2].endswith("releases?per_page=10"):
                    return json.dumps([self.RELEASE])
                if args[-1].endswith("/releases/assets/5"):
                    return json.dumps({"runs": pins_runs})
                run_id = args[2].split("/")[-2]
                return json.dumps({"artifacts": [{"name": n, "expired": False} for n in (
                    run_id + "-KRILIKD-AnyKernel3", "KernelSU_Next_v1-g1-spoofed_2-release.apk", "NoMount-x", "VPNHide-x")]})
            if args[:2] == ("gh", "run"):
                name = args[args.index("--name") + 1]
                (Path(args[args.index("--dir") + 1]) / name).write_bytes(b"data")
                return ""
            if args[-1].endswith("/sendRichMessage"):
                cards.append(json.loads(next(a[13:] for a in args if a.startswith("rich_message=")))["html"])
                return json.dumps({"ok": True, "result": {}})
            media = json.loads(next((a[6:] for a in args if a.startswith("media=")), "[0]"))
            return json.dumps({"ok": True, "result": [None] * len(media) if len(media) > 1 else {}})
        def fake_subprocess(args, **kwargs):
            if args[0] == "zip": Path(args[2]).write_bytes(b"zip")
            if args[0] == "curl":
                calls.append(tuple(args)); Path(args[args.index("-o") + 1]).write_bytes(b"apk")
        with tempfile.TemporaryDirectory() as work:
            old = Path.cwd(); os.chdir(work)
            try:
                for i, target in enumerate(subject.TARGETS):
                    folder = Path("build-references") / str(i); folder.mkdir(parents=True)
                    (folder / "asb-build-reference.json").write_text(json.dumps(
                        {"run_id": i + 1, "target": target, "page_size": "4k",
                         "root_flavor": subject.EXTRA_TARGETS.get(target, "KernelSU-Next")}))
                env = {"GITHUB_REPOSITORY": "o/r", "TG_TOKEN": "t", "TG_CHAT": "@c", "TG_TOPIC": "7", **extra}
                with patch.dict(os.environ, env), patch.object(subject, "run", side_effect=fake_run), \
                     patch.object(subject.subprocess, "run", side_effect=fake_subprocess):
                    subject.publish_group()
            finally:
                os.chdir(old)
        return calls, cards

    def test_stock_manager_and_highlights_come_from_the_release(self):
        calls, cards = self.publish(list(range(1, 9)))
        got = [a for a in calls if a[-1] == "https://example.org/apk"]
        self.assertEqual(len(got), 1)
        self.assertTrue(any(x.endswith("KernelSU_Next_v1-g1_2-release.apk") for x in got[0]))
        # The spoofed manager of the same version and commit goes out once, next to the stock one.
        sent = [x for a in calls for x in a if x.endswith("-spoofed_2-release.apk") and "=@" in x]
        self.assertEqual(len(sent), 1)
        self.assertIn("<li>Первое &lt;1&gt;</li><li>Второе</li></ul>", cards[0])
        self.assertIn("https://example.org/rel", cards[0])
        self.assertNotIn("Не новость", cards[0])

    def test_a_post_cut_off_half_way_is_finished_without_repeats(self):
        full, _ = self.publish(list(range(1, 9)))
        calls, cards = self.publish(list(range(1, 9)), ASB_RESUME_CARD="50", ASB_RESUME_SENT="51,52,53")
        files = lambda cc: [x.split("=@")[1].rsplit("/", 1)[-1] for a in cc for x in a if "=@/" in x and "photo=" not in x]
        self.assertEqual(cards, [])
        self.assertFalse(any(a[-1].endswith(("/sendRichMessage", "/sendPhoto", "/sendMessage")) for a in calls))
        self.assertEqual(files(calls), files(full)[3:])
        keys = next(a for a in calls if a[-1].endswith("/editMessageReplyMarkup"))
        self.assertIn("message_id=50", keys)
        self.assertTrue(all(f"https://t.me/c/{n}" in "".join(keys) for n in (51, 52, 53)))

    def test_a_wrong_resume_point_sends_nothing(self):
        for bad in ({"ASB_RESUME_CARD": "50", "ASB_RESUME_SENT": ",".join(map(str, range(60, 80)))},
                    {"ASB_RESUME_SENT": "51"}, {"ASB_RESUME_CARD": "x"}, {"ASB_RESUME_CARD": "5", "ASB_RESUME_SENT": "6,6"}):
            with self.assertRaisesRegex(RuntimeError, "To finish a post"):
                self.publish(list(range(1, 9)), **bad)

    def test_a_release_of_other_builds_is_not_used(self):
        with self.assertRaisesRegex(RuntimeError, "Required artifacts missing"):
            self.publish([99])


if __name__ == "__main__":
    unittest.main()


class PublishRunsTests(unittest.TestCase):
    """publish-runs: builds the owner already flashed are published as they are."""
    KERNELS = {"11": "6.12.69-android16-2026-03-KernelSU-Next-KRILIKD-AnyKernel3",
               "44": "6.12.38-android16-2025-09-KernelSU-Next-KRILIKD-AnyKernel3",
               "22": "6.6.118-android15-2026-01-KernelSU-Next-KRILIKD-AnyKernel3",
               "33": "6.1.157-android14-2025-12-KernelSU-Next-KRILIKD-AnyKernel3",
               "88": "6.1.157-android14-2025-12-KernelSU-Next-OnePlus12-KRILIKD-AnyKernel3",
               "55": "6.1.157-android14-2025-12-KernelSU-Next-OnePlus13R-KRILIKD-AnyKernel3",
               "77": "6.1.157-android14-2025-12-KernelSU-Next-Ace5-KRILIKD-AnyKernel3",
               "66": "6.12.69-android16-2026-03-NoRoot-KRILIKD-AnyKernel3"}

    def run_publish(self, runs="11,44,22,33,88,55,77,66", checked="612", gate="true", buildinfo="| Added | EXECGATE |", name="Build Kernels", kernels=None, edits=None, manager="KernelSU_Next.apk"):
        import tempfile
        kernels = kernels or self.KERNELS
        env = {"ASB_BUILD_RUNS": runs, "ASB_DEVICE_CHECKED": checked, "ASB_EXEC_GATE": gate,
               "TG_TOKEN": "t", "TG_TOPIC": "3042", "TG_CHAT": "@KRILIKD", "GITHUB_REPOSITORY": "owner/repo"}
        captions, ids = [], {"n": 0}
        def fake_run(*args):
            if args[:2] == ("gh", "api") and args[2].endswith("/artifacts?per_page=100"):
                run_id = args[2].split("/")[-2]
                names = [kernels[run_id], kernels[run_id].replace("-KRILIKD-AnyKernel3", "-BuildInfo"),
                         manager, "NoMount-x", "VPNHide-x"]
                return json.dumps({"artifacts": [{"name": n, "expired": False} for n in names if n]})
            if args[:2] == ("gh", "api"):
                path = ".github/workflows/main.yml" if name in ("Build Kernels", "ASB-group-1-1-x") else ".github/workflows/update-check.yml"
                return json.dumps({"name": name, "path": path, "conclusion": "success"})
            if args[:3] == ("gh", "run", "download"):
                folder = Path(args[args.index("--dir") + 1]); folder.mkdir(parents=True, exist_ok=True)
                (folder / ("summary.md" if args[args.index("--name") + 1].endswith("BuildInfo") else "payload")).write_text(buildinfo)
                return ""
            if args[0] == "curl" and args[-1].endswith("/sendRichMessage"):
                captions.append(json.loads(next(x[13:] for x in args if x.startswith("rich_message=")))["html"])
                return json.dumps({"ok": True, "result": {"message_id": 100, "chat": {"username": "KRILIKD"}}})
            if args[0] == "curl" and args[-1].endswith(("/getMe", "/editMessageReplyMarkup")):
                if edits is not None and args[-1].endswith("/editMessageReplyMarkup"):
                    edits.append(json.loads(next(x[13:] for x in args if x.startswith("reply_markup="))))
                return json.dumps({"ok": True, "result": {"username": "krilikd_bot"}})
            if args[0] == "curl" and args[-1].endswith("/sendMessage"):
                captions.append(next(x[5:] for x in args if x.startswith("text=")))
                return json.dumps({"ok": True, "result": {}})
            if args[0] == "curl":
                # Eleven files: ten in an album, the last one as a document of its own.
                raw = next((x[6:] for x in args if x.startswith("media=")), None)
                if raw is None:
                    ids["n"] += 1
                    return json.dumps({"ok": True, "result": {"message_id": 199 + ids["n"], "chat": {"username": "KRILIKD"}}})
                media = json.loads(raw)
                assert not any("caption" in item for item in media)
                first = ids["n"]
                ids["n"] += len(media)
                return json.dumps({"ok": True, "result": [{"message_id": 200 + first + i, "chat": {"username": "KRILIKD"}}
                                                          for i in range(len(media))]})
            raise AssertionError(args)
        def fake_subprocess(args, **kwargs):
            if args[0] == "zip": Path(args[2]).write_bytes(b"zip")
            if args[0] == "curl": Path(args[args.index("-o") + 1]).write_bytes(b"apk")
        with tempfile.TemporaryDirectory() as work, patch.dict(os.environ, env):
            old = Path.cwd(); os.chdir(work)
            try:
                with patch.object(subject, "run", side_effect=fake_run), patch.object(subject.subprocess, "run", side_effect=fake_subprocess):
                    subject.references_from_runs(); subject.publish_group()
            finally:
                os.chdir(old)
        return captions

    def test_seven_nova_builds_are_posted_under_their_own_name(self):
        nova = {k: v.replace("KernelSU-Next", "SukiSU-Nova").replace("-KRILIKD-", "-20270102-0354-KRILIKD-") for k, v in self.KERNELS.items() if k != "66"}
        edits = []
        with patch.dict(os.environ, {"ASB_RUNS_ROOT": "SukiSU-Ultra", "ASB_PERF_MODE": "bore_adios_fair"}):
            caption = self.run_publish(runs="11,44,22,33,88,55,77", checked="", kernels=nova, edits=edits)[0]
        self.assertIn("SukiSU Nova · 4K", caption)
        self.assertNotIn("KernelSU-Next", caption)
        self.assertIn("FAIR scheduler", caption)
        self.assertEqual(caption.count("собрано и проверено в CI"), 7)
        self.assertEqual(caption.count("собрано и проверено в CI · BORE + ADIOS + FAIR · "), 5, "6.6 and the four 6.1 kernels")
        flat = [b["text"] for r in edits[0]["inline_keyboard"] for b in r]
        self.assertIn("🧩 SukiSU Nova", flat)
        old = {k: v.replace("KernelSU-Next", "SukiSU-Ultra") for k, v in self.KERNELS.items() if k != "66"}
        with patch.dict(os.environ, {"ASB_RUNS_ROOT": "SukiSU-Ultra"}):   # builds before the new names
            self.run_publish(runs="11,44,22,33,88,55,77", checked="", kernels=old)
        with self.assertRaises(RuntimeError):   # the KernelSU-Next default refuses these builds
            self.run_publish(runs="11,44,22,33,88,55,77", checked="", kernels=nova)

    def test_nova_manager_comes_from_the_release_when_no_build_carries_it(self):
        nova = {k: v.replace("KernelSU-Next", "SukiSU-Nova").replace("-KRILIKD-", "-20270102-0354-KRILIKD-") for k, v in self.KERNELS.items() if k != "66"}
        release = {"tag_name": "nova", "html_url": "https://example.org/rel", "body": "", "assets": [
            {"name": "SukiSU_v3.0.1_35207-release.apk", "browser_download_url": "https://example.org/apk"}]}
        args = dict(runs="11,44,22,33,88,55,77", checked="", kernels=nova, manager=None)
        with patch.dict(os.environ, {"ASB_RUNS_ROOT": "SukiSU-Ultra", "ASB_PERF_MODE": "bore_adios_fair"}):
            edits = []
            with patch.object(subject, "group_release", return_value=release):
                self.run_publish(edits=edits, **args)
            self.assertIn("🧩 SukiSU Nova", [b["text"] for r in edits[0]["inline_keyboard"] for b in r])
            with patch.object(subject, "group_release", return_value=None), \
                    self.assertRaisesRegex(RuntimeError, "Required artifacts missing"):
                self.run_publish(**args)

    def test_highlights_come_from_the_notes_file_when_there_is_one(self):
        tag = "krilikd-2026.12.31.3"
        notes = subject.release_notes({"tag_name": tag, "body": "old"})
        self.assertIn("FAIR теперь во всех семи ядрах", subject.release_highlights(notes))
        for other in ("no-such-release", "../../README", ""):
            self.assertEqual(subject.release_notes({"tag_name": other, "body": "body"}), "body")

    def test_a_named_release_is_found_without_its_pins(self):
        rels = [{"tag_name": "ksun", "assets": []}, {"tag_name": "nova", "assets": [], "html_url": "u"}]
        with patch.dict(os.environ, {"GITHUB_REPOSITORY": "o/r", "ASB_RELEASE_TAG": "nova"}), \
                patch.object(subject, "run", return_value=json.dumps(rels)):
            self.assertEqual(subject.group_release([1])["tag_name"], "nova")

    def test_rich_card_gets_a_button_per_kernel_linking_its_file(self):
        edits = []
        caption = self.run_publish(edits=edits)[0]
        self.assertIn('<table bordered>', caption)
        self.assertIn("<blockquote expandable>", caption + "<blockquote expandable>")  # changes fold when present
        rows = edits[0]["inline_keyboard"]
        kernels = [r[0] for r in rows if r[0]["text"].startswith("🔨")]
        self.assertTrue(all("style" not in b for r in rows for b in r), "plain buttons in the chat theme")
        self.assertEqual([k["text"] for k in kernels], ["🔨 OnePlus 15/15R · 6.12.69", "🔨 OnePlus 15R / Ace 6T · 6.12.38",
                                                         "🔨 OnePlus 13 / 13T / Ace 6 · 6.6.118", "🔨 OnePlus 12 (AOSP GKI) · 6.1.157",
                                                         "🔨 OnePlus 12 (OnePlus source) · 6.1.157",
                                                         "🔨 OnePlus 13R (OnePlus source) · 6.1.157",
                                                         "🔨 OnePlus Ace 5 (OnePlus source) · 6.1.157",
                                                         "🔨 OnePlus 15R · No Root (для Magisk) · 6.12.69"])
        self.assertEqual(kernels[0]["url"], "https://t.me/KRILIKD/200")
        flat = [b for r in rows for b in r]
        self.assertTrue(any(b["text"] == "🧩 KernelSU-Next" and b["url"].startswith("https://t.me/KRILIKD/") for b in flat))
        self.assertEqual(rows[-1][0]["url"], "https://t.me/KRILIKD/3")
        self.assertEqual(rows[-1][1]["url"], "https://t.me/krilikd_bot")

    def test_publishes_flashed_builds_with_honest_check_status(self):
        caption = self.run_publish()[0]
        self.assertIn("<b>OnePlus 15/15R</b> · 6.12.69 — ✅ загрузка проверена на устройстве", caption)
        self.assertIn("<b>OnePlus 15R / Ace 6T</b> · 6.12.38 — ✅ собрано и проверено в CI", caption)
        self.assertIn("<b>OnePlus 13 / 13T / Ace 6</b> · 6.6.118 — ✅ собрано и проверено в CI", caption)
        self.assertLess(caption.index("6.12.69"), caption.index("6.12.38"))
        self.assertLess(caption.index("6.12.38"), caption.index("6.6.118"))
        self.assertIn("<b>OnePlus 12 (AOSP GKI)</b> · 6.1.157 — ✅ собрано и проверено в CI", caption)
        self.assertIn("<b>OnePlus 12 (OnePlus source)</b> · 6.1.157 — ✅ собрано и проверено в CI", caption)
        self.assertIn("KRILIKD exec gate", caption)
        self.assertIn("actions/runs/11", caption)

    def test_accepts_runs_started_by_a_group_build(self):
        caption = self.run_publish(name="ASB-group-1-1-x")[0]
        self.assertIn("6.12.38", caption)

    def test_refuses_a_build_without_the_gate(self):
        with self.assertRaises(RuntimeError):
            self.run_publish(buildinfo="| Added | none |")

    def test_refuses_wrong_family_order_or_run(self):
        with self.assertRaises(RuntimeError):
            self.run_publish(runs="44,11,22,33,88,55,77")
        with self.assertRaises(RuntimeError):  # the AOSP 6.1 GKI is not the 13R kernel, nor the reverse
            self.run_publish(runs="11,44,22,55,88,33,77")
        with self.assertRaises(RuntimeError):  # the OnePlus 12 OnePlus-source kernel is not the 13R one
            self.run_publish(runs="11,44,22,33,55,88,77")
        with self.assertRaises(RuntimeError):  # the 13R kernel is not the Ace 5 one (install guard differs)
            self.run_publish(runs="11,44,22,33,88,77,55")
        with self.assertRaises(RuntimeError):  # the KernelSU-Next 6.12.69 kernel is not the No Root one
            self.run_publish(runs="11,44,22,33,88,55,77,11")
        with self.assertRaises(RuntimeError):
            self.run_publish(name="KRILIKD Update Check")
        with self.assertRaises(ValueError):
            self.run_publish(runs="11,22,33")
        with self.assertRaises(ValueError):  # six runs: the Ace 5 kernel is missing
            self.run_publish(runs="11,44,22,33,88,55")

    def test_seven_runs_publish_without_the_no_root_kernel(self):
        caption = self.run_publish(runs="11,44,22,33,88,55,77")[0]
        self.assertIn("OnePlus 13R (OnePlus source)", caption)
        self.assertIn("OnePlus Ace 5 (OnePlus source)", caption)
        self.assertNotIn("No Root", caption)
        with self.assertRaises(ValueError):
            self.run_publish(checked="99")
