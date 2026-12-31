#!/usr/bin/env python3
"""Dispatch a single KernelSU-Next build and deliver its files to the ASB topic."""
import html
import json
import re
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

TARGETS = {
    "OnePlus 12 · android14-6.1.157": ("6.1.x-android14", "2025-12"),
    "OnePlus 12 · android14-6.1.157 (OnePlus source)": ("6.1.x-android14", "2025-12"),
    "OnePlus 13 / 13T / Ace 6 · android15-6.6.118": ("6.6.x-android15", "2026-01"),
    "OnePlus 15/15R · android16-6.12.69": ("6.12.x-android16", "2026-03"),
    "Ace 6T / 15R · android16-6.12.38": ("6.12.x-android16", "2025-09"),
    "OnePlus 13R · android14-6.1.157 (OnePlus source)": ("6.1.x-android14", "2025-12"),
    "OnePlus Ace 5 · android14-6.1.157 (OnePlus source)": ("6.1.x-android14", "2025-12"),
    "OnePlus 15R No Root · android16-6.12.69": ("6.12.x-android16", "2026-03"),
}


ROOT_FLAVORS = ("KernelSU-Next", "KernelSU", "BakaSU", "SukiSU-Ultra", "KowSU", "FinaSU")
# Display order (group post, release run_ids): 6.12.69, 6.12.38, 6.6, 6.1 OnePlus 12 (GKI), 6.1
# OnePlus 12 (OnePlus source), 6.1 OnePlus 13R, 6.1 OnePlus Ace 5, then the extra 6.12.69 No Root
# kernel (extras stay last: it is optional).
TARGET_ORDER = ("OnePlus 15/15R · android16-6.12.69", "Ace 6T / 15R · android16-6.12.38",
                "OnePlus 13 / 13T / Ace 6 · android15-6.6.118", "OnePlus 12 · android14-6.1.157",
                "OnePlus 12 · android14-6.1.157 (OnePlus source)",
                "OnePlus 13R · android14-6.1.157 (OnePlus source)", "OnePlus Ace 5 · android14-6.1.157 (OnePlus source)",
                "OnePlus 15R No Root · android16-6.12.69")
TARGET_IDS = dict(zip(TARGET_ORDER, ("612", "61238", "66", "61", "61op12", "6113r", "61ace5", "612noroot")))
# Kernel artifact name prefix per target (the sublevel the build reports).
TARGET_PREFIX = dict(zip(TARGET_ORDER, ("6.12.69-", "6.12.38-", "6.6.118-", "6.1.157-", "6.1.157-", "6.1.157-", "6.1.157-", "6.12.69-")))
# Built from the phone's own OnePlus source (kernel_source=oneplus): the phone selector main.yml
# takes in oneplus_branch, and the tag build.yml appends to its artifact names. The AOSP 6.1 GKI
# is OnePlus 12 only; it does not boot on the 13R or Ace 5. The Ace 5 (same board) builds the 13R
# branch: its own sm8650_b_16.0.0_ace_5 is 6.1.141, older than stock, and is refused
# (.github/oneplus-devices.json ace_5 evidence). The OnePlus 12 gets a second kernel the same way
# (owner, 18.12.2026): its own sm8650_b_16.0.0_oneplus12 is 6.1.141 and refused as well, so the
# OnePlus-source kernel for it is cut from the 13R branch of the shared SM8650 tree. It has not
# been booted on a OnePlus 12 yet - the AOSP GKI kernel stays beside it, and the device list says so.
ONEPLUS_SOURCE = {"OnePlus 12 · android14-6.1.157 (OnePlus source)":
                      ("oneplus_12:oneplus/sm8650_b_16.0.0_oneplus_13r", "OnePlus12"),
                  "OnePlus 13R · android14-6.1.157 (OnePlus source)": ("oneplus_13r", "OnePlus13R"),
                  "OnePlus Ace 5 · android14-6.1.157 (OnePlus source)":
                      ("ace_5:oneplus/sm8650_b_16.0.0_oneplus_13r", "Ace5")}
# Extra kernels built once IN ADDITION to the selected root flavour(s), with a fixed root
# flavour: a OnePlus 15R user runs Magisk, so a kernel without root (flash it, then install or
# patch Magisk as usual). Never instead of the KernelSU-Next kernels; no manager goes with it.
EXTRA_TARGETS = {"OnePlus 15R No Root · android16-6.12.69": "No Root"}
STANDARD_TARGETS = tuple(t for t in TARGET_ORDER if t not in EXTRA_TARGETS)
# Root flavour as it appears in artifact names (build.yml variant).
ARTIFACT_VARIANT = {"No Root": "NoRoot"}


def kernel_artifact_suffix(target, root):
    """End of the AnyKernel3 artifact name of a target's build: variant, phone tag, KRILIKD."""
    tag = ONEPLUS_SOURCE.get(target, ("", ""))[1]
    return "-" + ARTIFACT_VARIANT.get(root, root) + ("-" + tag if tag else "") + "-KRILIKD-AnyKernel3"


def extra_noroot_enabled():
    value = os.environ.get("ASB_EXTRA_NOROOT_15R", "true").strip().lower() or "true"
    if value not in ("true", "false"):
        raise ValueError("Invalid extra No Root kernel selection")
    return value == "true"

FEATURE_INPUTS = {"susfs":"use_susfs", "nomount":"use_nomount", "bbg":"use_bbg", "net":"use_net", "ds":"use_ds", "ntsync":"use_ntsync", "bpf":"use_bpf", "vpnhide":"use_vpnhide", "usb":"use_usb_arsenal"}
DISABLABLE = set(FEATURE_INPUTS) | {"ptrace", "unicode"}

def feature_settings(root, family):
    disabled = {x.strip().lower() for x in os.environ.get("ASB_DISABLED_FEATURES", "").split(",") if x.strip()}
    if disabled - DISABLABLE:
        raise ValueError("Unknown disabled features: " + ", ".join(sorted(disabled - DISABLABLE)))
    if root == "FinaSU" and "susfs" in disabled:
        raise ValueError("FinaSU requires SUSFS")
    cfg = {arg: ("false" if name in disabled else "true") for name, arg in FEATURE_INPUTS.items()}
    if root in ("KowSU", "No Root"): cfg["use_susfs"] = "false"  # SUSFS needs KernelSU (No Root: main.yml drops it too)
    cfg["compatibility_patches"] = ("none" if {"ptrace", "unicode"} <= disabled else "unicode" if "ptrace" in disabled else "ptrace" if "unicode" in disabled else "both")
    perf = os.environ.get("ASB_PERF_MODE", "bore_adios")
    power = os.environ.get("ASB_POWER_FEATURES", "all")
    if perf not in ("true", "false", "bore", "bore_adios", "bore_adios_fair") or power not in ("all", "both", "rekernel", "wakeup-blocker", "sdp-900ma", "none"):
        raise ValueError("Invalid performance or power feature selection")
    # 6.6 and 6.1 have BORE, ADIOS, FAIR, Re-Kernel and the wakeup blocker too, but not SDP 900 mA.
    main_family = family == "6.12.x-android16"
    cfg["use_perf"] = perf
    cfg["power_app_features"] = power if main_family else {"all": "both", "sdp-900ma": "none"}.get(power, power)
    # Opt-in KRILIKD exec gate (reviewed for all group families). main.yml is
    # at the 25-input limit, so it travels as a suffix of compatibility_patches.
    gate = os.environ.get("ASB_EXEC_GATE", "false").strip().lower() or "false"
    if gate not in ("true", "false"):
        raise ValueError("Invalid KRILIKD exec gate selection")
    if gate == "true":
        cfg["compatibility_patches"] += "+exec-gate"
    return cfg

def matrix():
    selected = os.environ.get("ASB_ROOT_SELECTION", "KernelSU-Next")
    roots = ROOT_FLAVORS if selected == "All root managers" else (selected,)
    if any(root not in ROOT_FLAVORS + ("No Root",) for root in roots):
        raise ValueError("Unknown root implementation")
    for root in roots:
        for target in STANDARD_TARGETS: feature_settings(root, TARGETS[target][0])
    items = [{"target": target, "id": TARGET_IDS[target], "root_flavor": root,
              "root_id": root.lower().replace(" ", "-")}
             for target in STANDARD_TARGETS for root in roots]
    # The extra No Root kernel goes next to the selected flavour(s); a No Root selection already
    # builds that kernel, so it is not built twice.
    if extra_noroot_enabled():
        for target, root in EXTRA_TARGETS.items():
            if root in roots:
                continue
            feature_settings(root, TARGETS[target][0])
            items.append({"target": target, "id": TARGET_IDS[target], "root_flavor": root,
                          "root_id": root.lower().replace(" ", "-")})
    print("value=" + json.dumps({"include": items}, ensure_ascii=True, separators=(",", ":")))


def run(*args):
    attempts = 3 if args and args[0] == "gh" else 1
    for attempt in range(attempts):
        try:
            return subprocess.run(args, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True).stdout
        except subprocess.CalledProcessError as error:
            if attempt + 1 == attempts:
                if args and args[0] == "gh":
                    raise RuntimeError("GitHub API or artifact download failed after retries") from None
                try:
                    details = json.loads(error.stdout or "{}").get("description", "")
                except ValueError:
                    details = ""
                raise RuntimeError("Telegram request failed" + (": " + str(details)[:200] if details else "")) from None
            time.sleep(5 * (attempt + 1))


def telegram(method, *fields):
    command = ["curl", "--silent", "--show-error", "--fail-with-body", "--max-time", "180"]
    for field in fields:
        command += ["--form-string", field]
    command.append("https://api.telegram.org/bot" + os.environ["TG_TOKEN"] + "/" + method)
    response = json.loads(run(*command))
    if not response.get("ok"):
        raise RuntimeError("Telegram rejected " + method + ": " + str(response.get("description", "unknown error")))
    return response["result"]


def main():
    target = os.environ["ASB_TARGET"]
    family, patch = TARGETS[target]
    page = os.environ["ASB_PAGE_SIZE"]
    root = os.environ.get("ASB_ROOT_FLAVOR", "KernelSU-Next")
    if root not in ROOT_FLAVORS + ("No Root",):
        raise ValueError("Unknown root implementation")
    if target in EXTRA_TARGETS and root != EXTRA_TARGETS[target]:
        raise ValueError(f"{target} is built with {EXTRA_TARGETS[target]} only")
    token, topic = os.environ.get("TG_TOKEN", ""), os.environ.get("TG_TOPIC", "")
    deferred = os.environ.get("ASB_DEFER_PUBLISH") == "1"
    if page != "4k":
        raise RuntimeError("Only 4k is supported by this group build")
    if not deferred and (not token or not topic.isdecimal() or int(topic) <= 0):
        raise RuntimeError("Bot token and valid ASB_KERNEL_TOPIC_ID are required")

    repo = os.environ["GITHUB_REPOSITORY"]
    request = "ASB-group-" + os.environ["GITHUB_RUN_ID"] + "-" + os.environ["GITHUB_RUN_ATTEMPT"] + "-" + family + "-" + root.replace(" ", "-")
    if len({p for fam, p in TARGETS.values() if fam == family}) > 1:
        request += "-" + patch  # two targets of one family (6.12.69 and 6.12.38) need distinct IDs
    source = "aosp"
    if target in ONEPLUS_SOURCE:
        # OnePlus source (13R, Ace 5): the phone selector rides after "@" in oneplus_branch; the run keeps the
        # whole value as its name (main.yml run-name, resolve_source_and_known_good.sh).
        phone, tag = ONEPLUS_SOURCE[target]
        request += "-" + tag + "@" + phone
        source = "oneplus"
    args = {"oneplus_branch": request, "kernel_build_version": family, "os_patch_level": patch,
            "page_size": page, "root_flavor": root, "release_type": "CI",
            "commit_mode": "latest", "kernel_source": source,
            "keep_kmi": "true", "allow_version_mismatch": "false"}
    features = feature_settings(root, family)
    args.update(features)
    cmd = ["gh", "workflow", "run", "main.yml", "--repo", repo, "--ref", "main"]
    for key, value in args.items():
        cmd += ["-f", key + "=" + value]
    subprocess.run(cmd, check=True)
    deadline = time.monotonic() + 150 * 60
    run_id = None
    while time.monotonic() < deadline:
        runs = json.loads(run("gh", "run", "list", "--repo", repo, "--workflow", "main.yml",
                              "--branch", "main", "--limit", "100",
                              "--json", "databaseId,displayTitle,status,conclusion"))
        matches = [item for item in runs if item["displayTitle"] == request]
        if len(matches) > 1:
            raise RuntimeError("Multiple builds have the same request ID; refusing ambiguous publication")
        if matches:
            entry = matches[0]
            run_id = entry["databaseId"]
            if entry["status"] == "completed":
                if entry["conclusion"] != "success":
                    raise RuntimeError(f"Kernel build {run_id} finished with {entry['conclusion']}")
                break
        time.sleep(30)
    else:
        raise RuntimeError(f"Kernel build did not finish in time: {run_id or request}")

    if deferred:
        Path("asb-build-reference.json").write_text(json.dumps({"run_id": run_id, "target": target, "page_size": page, "root_flavor": root, "features": features}))
    else:
        publish(run_id, target, page)


def publish(run_id, target, page):
    repo = os.environ["GITHUB_REPOSITORY"]
    token = os.environ["TG_TOKEN"]
    topic = os.environ["TG_TOPIC"]
    url = f"https://github.com/{repo}/actions/runs/{run_id}"
    artifacts = json.loads(run("gh", "api", f"repos/{repo}/actions/runs/{run_id}/artifacts?per_page=100"))["artifacts"]
    names = [a["name"] for a in artifacts if not a["expired"]]
    kernel = [name for name in names if name.endswith("-AnyKernel3")]
    managers = [name for name in names if name.endswith(".apk") and "spoofed" not in name.lower()]
    modules = [name for name in names if name.startswith(("NoMount-", "VPNHide-"))]
    if len(kernel) != 1 or (not managers and os.environ.get("ASB_ROOT_FLAVOR") != "No Root"):
        raise RuntimeError("A unique kernel artifact and KernelSU-Next manager were not found in " + url)

    chat = "chat_id=" + os.environ["TG_CHAT"]
    thread = "message_thread_id=" + topic
    header = (f"🛠 <b>KRILIKD · тестовая сборка</b>\n"
              f"📱 {html.escape(target)} · {page}\n"
              "🔑 KernelSU-Next\n"
              "Сборка основана на выбранной ветке GKI. Совместимость с конкретной прошивкой "
              "и успешная загрузка требуют проверки на устройстве.\n"
              f'🔗 <a href="{url}">Сборка и сведения на GitHub</a>')
    print("Publishing build", run_id, "for", target, flush=True)
    telegram("sendMessage", chat, thread, "parse_mode=HTML", "text=" + header)
    print("Published build summary", flush=True)
    for name in kernel + managers + modules:
        with tempfile.TemporaryDirectory() as temporary:
            folder = str(Path(temporary) / "contents")
            Path(folder).mkdir()
            print("Downloading artifact", name, flush=True)
            run("gh", "run", "download", str(run_id), "--repo", repo, "--name", name, "--dir", folder)
            files = list(Path(folder).rglob("*"))
            files = [path for path in files if path.is_file()]
            if not files:
                raise RuntimeError("Empty artifact: " + name)
            if name.endswith("-AnyKernel3"):
                archive = Path(temporary) / (name + ".zip")
                subprocess.run(["zip", "-qr", str(archive), "."], cwd=folder, check=True)
                file = archive
            elif len(files) == 1:
                file = files[0]
            else:
                archive = Path(temporary) / (name + ".zip")
                subprocess.run(["zip", "-qr", str(archive), "."], cwd=folder, check=True)
                file = archive
            if file.stat().st_size > 49_000_000:
                telegram("sendMessage", chat, thread, "text=" + name + "\nФайл доступен в артефактах сборки: " + url)
                continue
            command = ["curl", "--silent", "--show-error", "--fail-with-body", "--max-time", "180",
                       "--form-string", chat, "--form-string", thread,
                       "--form-string", "caption=" + name, "--form", "document=@" + str(file),
                       "https://api.telegram.org/bot" + token + "/sendDocument"]
            print("Sending artifact", name, flush=True)
            response = json.loads(run(*command))
            if not response.get("ok"):
                raise RuntimeError("Telegram did not accept " + name)
            print("Sent artifact", name, flush=True)
    print("Published kernel and companion artifacts to the configured ASB topic.")


def references_from_runs():
    """Build references for completed main.yml runs (display order: 6.12.69, 6.12.38, 6.6, 6.1 OnePlus 12,
    6.1 OnePlus 12 (OnePlus source), 6.1 OnePlus 13R, 6.1 OnePlus Ace 5 and optionally the 6.12.69 No Root kernel), so builds the owner already flashed
    are published as they are. Each run must be a successful Build Kernels run whose kernel
    artifact is the expected family, root flavour and phone; with the exec gate requested, its
    BuildInfo must list EXECGATE."""
    repo = os.environ["GITHUB_REPOSITORY"]
    ids = [x.strip() for x in os.environ.get("ASB_BUILD_RUNS", "").split(",") if x.strip()]
    if len(ids) not in (len(STANDARD_TARGETS), len(TARGET_ORDER)) or not all(x.isdecimal() for x in ids):
        raise ValueError("ASB_BUILD_RUNS needs seven run IDs: 6.12.69, 6.12.38, 6.6, 6.1 (OnePlus 12), "
                         "6.1 (OnePlus 12, OnePlus source), 6.1 (OnePlus 13R), 6.1 (OnePlus Ace 5), "
                         "and optionally an eighth: 6.12.69 No Root")
    checked = {x.strip() for x in os.environ.get("ASB_DEVICE_CHECKED", "").split(",") if x.strip()}
    if checked - set(TARGET_IDS.values()):
        raise ValueError("ASB_DEVICE_CHECKED takes " + ", ".join(TARGET_IDS.values()))
    gate = os.environ.get("ASB_EXEC_GATE", "false").strip().lower() == "true"
    flavor = os.environ.get("ASB_RUNS_ROOT", "").strip() or "KernelSU-Next"
    if flavor not in ROOT_FLAVORS:
        raise ValueError("ASB_RUNS_ROOT takes " + ", ".join(ROOT_FLAVORS))
    prefixes = TARGET_PREFIX
    out = Path("build-references")
    for target, run_id in zip(TARGET_ORDER, ids):
        root = EXTRA_TARGETS.get(target, flavor)
        info = json.loads(run("gh", "api", f"repos/{repo}/actions/runs/{run_id}"))
        # Group builds dispatch main.yml with a run-name (ASB-group-...), so the workflow file
        # identifies a Build Kernels run, not the run's name.
        if info.get("path") != ".github/workflows/main.yml" or info.get("conclusion") != "success":
            raise RuntimeError(f"Run {run_id} is not a successful Build Kernels run")
        names = [a["name"] for a in json.loads(run("gh", "api", f"repos/{repo}/actions/runs/{run_id}/artifacts?per_page=100"))["artifacts"] if not a["expired"]]
        kernels = [n for n in names if n.endswith("-AnyKernel3")]
        if (len(kernels) != 1 or not kernels[0].startswith(prefixes[target])
                or not kernels[0].endswith(kernel_artifact_suffix(target, root))):
            raise RuntimeError(f"Run {run_id} does not hold the {target} {root} kernel")
        if gate:
            info_name = kernels[0].replace("-KRILIKD-AnyKernel3", "-BuildInfo")
            with tempfile.TemporaryDirectory() as tmp:
                run("gh", "run", "download", run_id, "--repo", repo, "--name", info_name, "--dir", tmp)
                if not any("EXECGATE" in p.read_text(errors="ignore") for p in Path(tmp).rglob("*.md")):
                    raise RuntimeError(f"Run {run_id} was built without the exec gate")
        family = TARGETS[target][0]
        os.environ["ASB_EXEC_GATE"] = "true" if gate else "false"
        features = feature_settings(root, family)
        ref = {"run_id": int(run_id), "target": target, "page_size": "4k", "root_flavor": root,
               "features": features, "device_checked": TARGET_IDS[target] in checked}
        folder = out / ("asb-build-reference-" + TARGET_IDS[target])
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "asb-build-reference.json").write_text(json.dumps(ref))


# The name readers know, where it is not the build system's own.
ROOT_TITLES = {"SukiSU-Ultra": "SukiSU Nova"}


def root_title(root):
    return ROOT_TITLES.get(root, root)


BUGS_URL = "https://t.me/KRILIKD/3"
DEVICE_NAMES = {TARGET_ORDER[0]: ("OnePlus 15/15R", "6.12.69"), TARGET_ORDER[1]: ("OnePlus 15R / Ace 6T", "6.12.38"),
                TARGET_ORDER[2]: ("OnePlus 13 / 13T / Ace 6", "6.6.118"), TARGET_ORDER[3]: ("OnePlus 12 (AOSP GKI)", "6.1.157"),
                TARGET_ORDER[4]: ("OnePlus 12 (OnePlus source)", "6.1.157"),
                TARGET_ORDER[5]: ("OnePlus 13R (OnePlus source)", "6.1.157"),
                TARGET_ORDER[6]: ("OnePlus Ace 5 (OnePlus source)", "6.1.157"),
                TARGET_ORDER[7]: ("OnePlus 15R · No Root (для Magisk)", "6.12.69")}
# What a reader must know about a kernel before flashing it, after its status in the device list.
DEVICE_NOTES = {TARGET_ORDER[2]: "одно GKI-ядро для трёх телефонов на SM8750; прошивки 17.0.2.300 подходят",
                TARGET_ORDER[3]: "только OnePlus 12; на 13R и Ace 5 не загружается",
                TARGET_ORDER[4]: "OnePlus 12: собрано из исходников OnePlus для SM8650 (ветка 13R, 6.1.157); второй вариант, если GKI-ядро выше не пошло",
                TARGET_ORDER[5]: "собрано из исходников OnePlus для 13R",
                TARGET_ORDER[6]: "собрано из исходников OnePlus 13R (та же плата) для Ace 5 (PKG110)",
                TARGET_ORDER[7]: "без root: прошейте ядро, затем установите или пропатчите Magisk как обычно"}
FEATURE_NAMES = {"SUSFS": "SUSFS", "NoMount": "NoMount", "BBG": "Baseband Guard", "NET": "Networking",
                 "DS": "DroidSpaces", "NTSync": "NTSync", "BPF": "BTF / eBPF / FUSE-BPF", "VPN": "VPN Hide",
                 "USB": "USB Arsenal", "Ptrace": "Ptrace Leak Fix", "Unicode": "Unicode Fix", "Perf": "Performance patches",
                 "Perf/BORE": "Performance patches + BORE", "ADIOS": "ADIOS I/O scheduler", "FAIR": "FAIR scheduler", "Re-Kernel": "Re-Kernel",
                 "ASB wakeup blocker": "ASB wakeup blocker", "SDP900": "SDP 900 mA", "KRILIKD exec gate": "KRILIKD exec gate"}


def message_link(message, chat):
    """t.me link of a sent message: the public @name when the chat has one, else the c/ form."""
    if not isinstance(message, dict) or not str(message.get("message_id", "")).isdecimal():
        return ""
    name = str((message.get("chat") or {}).get("username") or (chat[1:] if chat.startswith("@") else ""))
    if name:
        return f"https://t.me/{name}/{message['message_id']}"
    cid = str((message.get("chat") or {}).get("id", ""))
    return f"https://t.me/c/{cid[4:]}/{message['message_id']}" if cid.startswith("-100") else ""


def rich_card(roots, references, enabled, feature_scope, gate, changes, device_lines, run_links, release=None):
    """The kernels card as a Telegram rich message (Bot API sendRichMessage): a table, the
    device list, the features and the changes folded into an expandable quote. Layout after
    the Wild Kernels cards; table cells hold plain text only."""
    e = html.escape
    parts = ["<h3>⚡ KRILIKD Kernels</h3>",
             "<p><i>GKI-ядра для OnePlus, связанные с AutoSystemBoost и KriZygisk</i></p>",
             '<table bordered><tr><th colspan="2" align="center">' + e(" · ".join(root_title(r) for r in roots)) + " · 4K</th></tr>"
             "<tr><td>Ветка</td><td>main</td></tr>"
             f"<tr><td>Ядер</td><td>{len(references)} собрано</td></tr></table>",
             "<p>Сборки: " + " · ".join(run_links) + "</p>"]
    if release:
        news = release_highlights(release_notes(release))
        if news:
            parts.append("<p><b>✨ Главное</b></p><ul>" + "".join(f"<li>{e(x)}</li>" for x in news) + "</ul>")
        parts.append(f'<p>📦 <a href="{e(release["html_url"])}">Релиз на GitHub: описание и контрольные суммы</a></p>')
    parts += [
             "<p><b>Устройства</b></p><ul>" + "".join(f"<li>{line}</li>" for line in device_lines) + "</ul>"]
    if enabled:
        parts.append("<p><b>Функции</b> " + e(feature_scope) + "</p><ul>" +
                     "".join(f"<li>{e(FEATURE_NAMES.get(x, x))}</li>" for x in enabled) + "</ul>")
    if gate:
        parts.append("<p>🚪 KRILIKD exec gate: KriZygisk ловит Zygote через ядро, без ptrace-трассировки init всю загрузку</p>")
    if changes:
        parts.append("<blockquote expandable>" + changes.replace("<blockquote expandable>", "").replace("</blockquote>", "")
                     .replace("\n", "<br>") + "</blockquote>")
    parts.append("<p>⚠️ Перед прошивкой сохраните boot/init_boot и держите способ восстановления.</p>")
    parts.append("<p>👇 Файлы — следом в теме и кнопками ниже.</p>")
    return "".join(parts)


def card_keyboard(buttons):
    """buttons: [(kind, text, url)] -> inline keyboard: one wide row per kernel (plain buttons in the
    chat's theme - Telegram's fixed green is not the KRILIKD tone), managers
    and modules side by side, then Bugs and the bot (the AI assistant answers there)."""
    kernels = [[{"text": t, "url": u}] for k, t, u in buttons if k == 0 and u]
    managers = [{"text": t, "url": u} for k, t, u in buttons if k == 1 and u]
    modules = [{"text": t, "url": u} for k, t, u in buttons if k == 2 and u]
    rows = kernels + [r for r in (managers[:3], managers[3:], modules) if r]
    bot = ""
    try:
        name = telegram("getMe").get("username", "")
        bot = "https://t.me/" + name if name else ""
    except (RuntimeError, ValueError, AttributeError):
        pass
    rows.append([{"text": "🐞 Bugs", "url": BUGS_URL}] + ([{"text": "🦉 Спросить бота", "url": bot}] if bot else []))
    return {"inline_keyboard": rows}


def group_release(run_ids):
    """The published GitHub release made of exactly these runs (its build-pins.json lists them),
    or None. Never raises: the post goes out without it."""
    repo = os.environ["GITHUB_REPOSITORY"]
    named = os.environ.get("ASB_RELEASE_TAG", "").strip()
    try:
        for rel in json.loads(run("gh", "api", f"repos/{repo}/releases?per_page=10")):
            pins = next((a for a in rel.get("assets", []) if a["name"] == "build-pins.json"), None)
            if rel.get("draft"):
                continue
            if named:
                # The caller names it: a release that went out without build-pins.json.
                if rel.get("tag_name") == named:
                    return rel
                continue
            if not pins:
                continue
            snap = json.loads(run("gh", "api", "-H", "Accept: application/octet-stream",
                                  f"repos/{repo}/releases/assets/{pins['id']}"))
            if {str(x) for x in snap.get("runs", [])} == {str(x) for x in run_ids}:
                return rel
    except Exception as exc:  # noqa: BLE001
        print("Release of these builds not found: " + type(exc).__name__, flush=True)
    return None


def release_notes(release):
    """The notes file of this release when the checkout has it (it may be corrected after publication), else the body."""
    tag = str(release.get("tag_name") or "")
    path = Path(__file__).resolve().parents[2] / "docs/releases" / (tag + ".md")
    if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", tag) and path.is_file():
        return path.read_text(encoding="utf-8")
    return release.get("body") or ""


def release_highlights(body):
    """Bold leads of the Russian "Новое" list in the release notes, plain text."""
    part = body.partition("\U0001f1f7\U0001f1fa Русский\n")[2].partition("**Новое**")[2].partition("\n###")[0]
    return [x.rstrip(".:") for x in re.findall(r"^- \*\*(.+?)\*\*", part, re.M)]


def resume_point(files):
    """(card message id, ids of the files already posted) from ASB_RESUME_CARD / ASB_RESUME_SENT; (0, []) for a new post."""
    card = os.environ.get("ASB_RESUME_CARD", "").strip()
    sent = [x.strip() for x in os.environ.get("ASB_RESUME_SENT", "").split(",") if x.strip()]
    if not card and not sent:
        return 0, []
    if not card.isdecimal() or not all(x.isdecimal() for x in sent) or len(set(sent)) != len(sent) or len(sent) >= files:
        raise RuntimeError("To finish a post give its card message id and the ids of the files already sent, fewer than all")
    return int(card), [int(x) for x in sent]


def publish_group():
    """Send the kernels and one copy of the shared files as one album."""
    repo = os.environ["GITHUB_REPOSITORY"]
    token, topic = os.environ.get("TG_TOKEN", ""), os.environ.get("TG_TOPIC", "")
    if not token or not topic.isdecimal() or int(topic) <= 0:
        raise RuntimeError("Bot token and valid ASB_KERNEL_TOPIC_ID are required")
    references = [json.loads(path.read_text()) for path in Path("build-references").glob("*/asb-build-reference.json")]
    for entry in references:
        entry.setdefault("root_flavor", "KernelSU-Next")  # older saved builds
    pairs = [(entry["target"], entry["root_flavor"]) for entry in references]
    extras = [pair for pair in pairs if pair[0] in EXTRA_TARGETS]
    roots = {root for target, root in pairs if target not in EXTRA_TARGETS}
    if (not roots or any(root not in ROOT_FLAVORS + ("No Root",) for root in roots)
            or len(set(pairs)) != len(pairs)
            or set(pairs) - set(extras) != {(target, root) for target in STANDARD_TARGETS for root in roots}
            or any(root != EXTRA_TARGETS.get(target) or root in roots for target, root in extras)
            or any(entry.get("page_size") != "4k" for entry in references)):
        raise RuntimeError("Missing, duplicate or unsupported device/root build references")
    root_order = ROOT_FLAVORS + ("No Root",)
    references.sort(key=lambda entry: (TARGET_ORDER.index(entry["target"]), root_order.index(entry["root_flavor"])))
    release = group_release([entry["run_id"] for entry in references])
    attachments = []
    common_added = False
    managers_added = set()
    with tempfile.TemporaryDirectory() as work:
        for index, entry in enumerate(references):
            run_id = entry["run_id"]
            artifacts = json.loads(run("gh", "api", f"repos/{repo}/actions/runs/{run_id}/artifacts?per_page=100"))["artifacts"]
            names = [item["name"] for item in artifacts if not item["expired"]]
            kernels = [name for name in names if name.endswith("-AnyKernel3")]
            managers = [name for name in names if name.endswith(".apk") and "spoofed" not in name.lower()]
            spoofed = [name for name in names if re.fullmatch(r"KernelSU_Next_.*-spoofed_\d+-release\.apk", name)]
            modules = [name for name in names if name.startswith(("NoMount-", "VPNHide-"))]
            root = entry["root_flavor"]
            from_release = ""
            if root == "KernelSU-Next" and root not in managers_added and not managers and release:
                # Runs of 24.12.2026 carry only the spoofed manager; their release holds the stock one.
                from_release = next((a["name"] for a in release["assets"]
                                     if re.fullmatch(r"KernelSU_Next_.*\.apk", a["name"]) and "spoofed" not in a["name"].lower()), "")
            if root == "SukiSU-Ultra" and root not in managers_added and not managers and release:
                # Interface 7 builds carry no manager: upstream has not released 3.0.1 on GitHub.
                from_release = next((a["name"] for a in release["assets"]
                                     if re.fullmatch(r"SukiSU.*\.apk", a["name"])), "")
            if len(kernels) != 1 or (root != "No Root" and root not in managers_added and not (managers or from_release)):
                raise RuntimeError(f"Required artifacts missing in build {run_id} ({root})")
            selected = sorted(kernels)
            if root != "No Root" and root not in managers_added:
                stock = from_release or sorted(managers)[0]
                selected.append(stock)
                # The spoofed manager only next to the stock one of the same version and commit.
                if root == "KernelSU-Next":
                    selected += [name for name in spoofed if name.replace("-spoofed_", "_") == stock]
                managers_added.add(root)
            if not common_added:
                selected += sorted(modules)
                common_added = True
            for number, name in enumerate(selected):
                folder = Path(work) / f"{index}-{number}"
                folder.mkdir()
                if name == from_release:
                    url = next(a["browser_download_url"] for a in release["assets"] if a["name"] == name)
                    try:
                        subprocess.run(["curl", "-fsSL", "--retry", "3", "--max-time", "180", "-o", str(folder / name), url], check=True)
                    except subprocess.CalledProcessError:
                        raise RuntimeError("Release manager not downloaded: " + name) from None
                else:
                    run("gh", "run", "download", str(run_id), "--repo", repo, "--name", name, "--dir", str(folder))
                files = [path for path in folder.rglob("*") if path.is_file()]
                if not files:
                    raise RuntimeError("Empty artifact: " + name)
                if name.endswith("-AnyKernel3") or len(files) != 1:
                    file = Path(work) / (name + ".zip")
                    subprocess.run(["zip", "-qr", str(file), "."], cwd=folder, check=True)
                else:
                    file = files[0]
                if file.stat().st_size > 49_000_000:
                    raise RuntimeError("Artifact exceeds Telegram upload limit: " + name)
                kind = 0 if name.endswith("-AnyKernel3") else 1 if name.endswith(".apk") else 2
                if kind == 0:
                    label, version = DEVICE_NAMES[entry["target"]]
                    text = f"🔨 {label} · {version}" + (f" · {root_title(root)}" if len(roots) > 1 and
                                                         entry["target"] not in EXTRA_TARGETS else "")
                elif kind == 1:
                    text = "🧩 " + root_title(root) + (" · spoofed" if "-spoofed_" in name else "")
                else:
                    text = "📦 " + ("VPN Hide" if name.startswith("VPNHide") else name.split("-")[0])
                attachments.append((kind, len(attachments), file, text))
        # Files go out after the description, grouped: kernels (device order), then the
        # manager(s), then the shared modules.
        kinds = {kind for kind, _, _, _ in attachments}
        labels_of = {str(file): (kind, text) for kind, _, file, text in attachments}
        attachments = [file for _, _, file, _ in sorted(attachments)]
        managers_word = ("менеджер (обычный и spoofed)" if any(t.endswith("spoofed") for _, t in labels_of.values())
                         else "менеджер")
        sample = references[0].get("features")
        feature_text = "Настройки сборки — в действиях GitHub."
        if sample:
            labels = {"use_susfs":"SUSFS", "use_nomount":"NoMount", "use_bbg":"BBG", "use_net":"NET", "use_ds":"DS", "use_ntsync":"NTSync", "use_bpf":"BPF", "use_vpnhide":"VPN", "use_usb_arsenal":"USB"}
            enabled = [label for key, label in labels.items() if sample.get(key) == "true"]
            compat = sample.get("compatibility_patches", "none")
            exec_gate = compat.endswith("+exec-gate")
            compat = compat.removesuffix("+exec-gate")
            if compat in ("both", "ptrace"): enabled.append("Ptrace")
            if compat in ("both", "unicode"): enabled.append("Unicode")
            perf = sample.get("use_perf")
            if perf in ("true", "bore", "bore_adios", "bore_adios_fair"): enabled.append("Perf/BORE" if perf != "true" else "Perf")
            if perf in ("bore_adios", "bore_adios_fair"): enabled.append("ADIOS")
            if perf == "bore_adios_fair": enabled.append("FAIR")
            power = sample.get("power_app_features", "none")
            if power in ("all", "both", "rekernel"): enabled.append("Re-Kernel")
            if power in ("all", "both", "wakeup-blocker"): enabled.append("ASB wakeup blocker")
            if power in ("all", "sdp-900ma"): enabled.append("SDP900")
            if exec_gate: enabled.append("KRILIKD exec gate")
            feature_text = "⚙️ Запрошено для 6.12: " + ", ".join(enabled) + ". Для других ядер состав может отличаться."
        else:
            enabled = []
        links, devices = [], []
        names = DEVICE_NAMES
        for target in TARGET_ORDER:
            entry = next((e for e in references if e["target"] == target), None)
            if entry is None:
                continue  # the extra No Root kernel was not built this time
            label, version = names[target]
            links.append(f'<a href="https://github.com/{repo}/actions/runs/{entry["run_id"]}">{html.escape(label)}</a>')
            status = ("✅ загрузка проверена на устройстве" if entry.get("device_checked")
                      else "✅ собрано и проверено в CI")
            notes = [DEVICE_NOTES[target]] if target in DEVICE_NOTES else []
            # The settings line below speaks for 6.12; say here what the other kernels have of it.
            perf_note = {"bore": "BORE", "bore_adios": "BORE + ADIOS", "bore_adios_fair": "BORE + ADIOS + FAIR"}.get((entry.get("features") or {}).get("use_perf"))
            if perf_note and not version.startswith("6.12"):
                notes.insert(0, perf_note)
            note = "".join(" · " + html.escape(n) for n in notes)
            devices.append(f"📱 <b>{html.escape(label)}</b> · {version} — {status}{note}")
        gate = bool(sample) and sample.get("compatibility_patches", "").endswith("+exec-gate")
        # What changed since the previous GitHub release (same data as the release notes).
        # Never blocks the post: without it the description is sent as before.
        changes = ""
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import release_changes
            ids = [str(e["run_id"]) for e in references
                   if e["root_flavor"] == "KernelSU-Next" or e["target"] in EXTRA_TARGETS] \
                or [str(e["run_id"]) for e in references]
            changes = release_changes.tg_block(list(dict.fromkeys(ids)))
        except Exception as exc:  # noqa: BLE001 - the post goes out without the block
            print("Changes since the previous release unavailable: " + type(exc).__name__, flush=True)
        text = ("⚡ <b>KRILIKD · ядра " + html.escape(", ".join(root_title(root) for root in root_order if root in roots)) + "</b>\n"
                "<i>GKI-ядра для OnePlus, связанные с AutoSystemBoost и KriZygisk</i>\n\n"
                + "\n".join(devices) + "\n\n"
                "🔑 4K · " + "ниже: " + ", ".join(
                    part for flag, part in ((0 in kinds, "ядра"), (1 in kinds, managers_word), (2 in kinds, "модули")) if flag) + "\n"
                f"{feature_text}\n"
                + ("🚪 KRILIKD exec gate: KriZygisk ловит Zygote через ядро, без ptrace-трассировки init всю загрузку\n" if gate else "")
                + (changes + "\n\n" if changes else "")
                + "⚠️ Перед прошивкой сохраните boot/init_boot и держите способ восстановления.\n"
                "🔗 Сборки: " + " · ".join(links)
                + (f'\n📦 <a href="{html.escape(release["html_url"])}">Релиз на GitHub</a>' if release else ""))

        # The description is its own message; the files follow it as captionless albums,
        # so the post reads top-down instead of text wedged between documents.
        chat = os.environ["TG_CHAT"]
        # A post cut off half-way is finished, not sent again: the card's message id and the ids of the
        # files already in the topic, in order. Only the missing files go out, then the card gets buttons.
        resume, sent = resume_point(len(attachments))
        rich = rich_card([r for r in root_order if r in roots], references, enabled,
                         "(запрошено для 6.12; для других ядер состав может отличаться)", gate, changes,
                         devices, links, release)
        # The KRILIKD banner opens the post (owner, 06.12.2026): a picture of our own instead of
        # a link preview drawn by GitHub. A refused banner never stops the post.
        banner = Path(os.environ.get("TG_BANNER", "") or "/nonexistent")
        if banner.is_file() and not resume:
            head = ("⚡ <b>KRILIKD Kernel</b> · новая сборка\n"
                    "<i>" + html.escape(", ".join(names[t][0] for t in TARGET_ORDER
                                                  if any(e["target"] == t for e in references))) + "</i>\n"
                    "Описание и файлы — ниже.")
            try:
                out = json.loads(run("curl", "--silent", "--show-error", "--max-time", "120",
                                     "--form-string", "chat_id=" + chat, "--form-string", "message_thread_id=" + topic,
                                     "--form-string", "parse_mode=HTML", "--form-string", "caption=" + head,
                                     "--form", "photo=@" + str(banner),
                                     "https://api.telegram.org/bot" + token + "/sendPhoto"))
                print("Published the banner" if out.get("ok") else
                      "Banner not accepted: " + str(out.get("description", ""))[:160], flush=True)
            except (RuntimeError, ValueError) as exc:
                print("Banner not sent: " + str(exc)[:160], flush=True)
        try:
            # Rich card first (table, folded changes); the plain HTML text stays the fallback.
            card = {"message_id": resume} if resume else telegram("sendRichMessage", "chat_id=" + chat, "message_thread_id=" + topic,
                            "rich_message=" + json.dumps({"html": rich}, ensure_ascii=False))
            print("Finishing the post " + str(resume) if resume else "Published the description (rich card)", flush=True)
        except RuntimeError as exc:
            print("Rich card not accepted (" + str(exc)[:160] + "); sending the plain description", flush=True)
            card = telegram("sendMessage", "chat_id=" + chat, "message_thread_id=" + topic,
                            "parse_mode=HTML", "link_preview_options=" + json.dumps({"is_disabled": True}),
                            "text=" + text)
            print("Published the description", flush=True)
        buttons = []
        for path, message_id in zip(attachments, sent):
            kind, label = labels_of[str(path)]
            buttons.append((kind, label, message_link({"message_id": message_id}, chat)))
        attachments = attachments[len(sent):]
        # Telegram limits the entire multipart request, not only each document. Split at
        # 40 MB to leave room for encoding; every file is still sent exactly once.
        groups, current, size = [], [], 0
        for path in attachments:
            n = path.stat().st_size
            if current and (size + n > 40_000_000 or len(current) >= 10):
                groups.append(current)
                current, size = [], 0
            current.append(path)
            size += n
        if current:
            groups.append(current)
        for group_index, group in enumerate(groups):
            cmd = ["curl", "--silent", "--show-error", "--fail-with-body", "--max-time", "300",
                   "--form-string", "chat_id=" + os.environ["TG_CHAT"],
                   "--form-string", "message_thread_id=" + topic]
            if len(group) == 1:
                cmd += ["--form", f"document=@{group[0]}",
                        "https://api.telegram.org/bot" + token + "/sendDocument"]
            else:
                media = []
                for index, path in enumerate(group):
                    media.append({"type": "document", "media": "attach://file" + str(index)})
                    cmd += ["--form", f"file{index}=@{path}"]
                cmd += ["--form-string", "media=" + json.dumps(media, ensure_ascii=False),
                        "https://api.telegram.org/bot" + token + "/sendMediaGroup"]
            result = json.loads(run(*cmd))
            delivered = result.get("result")
            if not result.get("ok") or (len(group) > 1 and (not isinstance(delivered, list) or len(delivered) != len(group))):
                raise RuntimeError("Telegram did not confirm all files in group " + str(group_index + 1))
            ids = [str(m["message_id"]) for m in (delivered if isinstance(delivered, list) else [delivered])
                   if isinstance(m, dict) and "message_id" in m]
            print("Published group", group_index + 1, "of", len(groups), "with", len(group), "files",
                  "(messages " + ",".join(ids) + ")" if ids else "", flush=True)
            for path, message in zip(group, delivered if isinstance(delivered, list) else [delivered]):
                kind, label = labels_of[str(path)]
                buttons.append((kind, label, message_link(message, chat)))
        # Buttons on the card that jump to each file. The files are already out; a refused
        # edit leaves the card without buttons and never fails the post.
        if isinstance(card, dict) and str(card.get("message_id", "")).isdecimal() and any(u for _, _, u in buttons):
            try:
                telegram("editMessageReplyMarkup", "chat_id=" + chat, "message_id=" + str(card["message_id"]),
                         "reply_markup=" + json.dumps(card_keyboard(buttons), ensure_ascii=False))
                print("Added file buttons to the card", flush=True)
            except RuntimeError as exc:
                print("Card buttons not added: " + str(exc)[:160], flush=True)



if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["matrix"]:
            matrix()
        elif sys.argv[1:] == ["publish-group"]:
            publish_group()
        elif sys.argv[1:] == ["publish-runs"]:
            references_from_runs()
            publish_group()
        else:
            main()
    except subprocess.CalledProcessError:
        print("ASB group build failed: an external command failed", file=sys.stderr)
        sys.exit(1)
    except (KeyError, ValueError, OSError, RuntimeError) as exc:
        print("ASB group build failed: " + str(exc), file=sys.stderr)
        sys.exit(1)
