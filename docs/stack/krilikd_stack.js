"use strict";
/* The "KRILIKD FACTORY" card of the modules' WebUI: paints the output of krilikd_stack.sh.
   The original is KRILIKD-KERNEL docs/stack/krilikd_stack.js; modules ship an identical copy.
   Values only go through textContent. Texts are Russian and English, other languages get English. */
window.KrilikdStack = (function () {
  var PARTS = [["kernel", "KRILIKD Kernel"], ["krisusfs", "KriSUSFS"], ["krizygisk", "KriZygisk"],
    ["krintegrity", "KRINTEGRITY"], ["asb", "AutoSystemBoost"]];
  var TEXT = {
    ru: { enabled: "включён", disabled: "выключен", absent: "не установлен", pending: "ждёт перезагрузки",
      removing: "удаляется", kernel_on: "работает", kernel_absent: "другое или старое", untrusted: "данные повреждены",
      unknown: "неизвестно", reboot: "Изменения модулей применятся после перезагрузки.",
      krisusfs_twice: "Включены KriSUSFS и его прежняя версия KriSUFS: удалите KriSUFS.",
      two_zygisk: "Включено несколько реализаций Zygisk: оставьте одну.",
      no_zygisk: "KRINTEGRITY нужен Zygisk, а ни одна реализация не включена.",
      no_susfs: "KriSUSFS включён, но ядро собрано без SUSFS." },
    en: { enabled: "on", disabled: "off", absent: "not installed", pending: "waits for a reboot",
      removing: "being removed", kernel_on: "running", kernel_absent: "another or older one", untrusted: "damaged data",
      unknown: "unknown", reboot: "Module changes apply after a reboot.",
      krisusfs_twice: "KriSUSFS and its former version KriSUFS are both on: remove KriSUFS.",
      two_zygisk: "Several Zygisk implementations are on: keep one.",
      no_zygisk: "KRINTEGRITY needs Zygisk, and no implementation is on.",
      no_susfs: "KriSUSFS is on, but the kernel was built without SUSFS." }
  };
  var CLASS = { enabled: "good", pending: "warn", removing: "warn", untrusted: "warn" };

  function parse(text) {
    var o = {};
    String(text || "").split("\n").forEach(function (line) {
      var at = line.indexOf("=");
      if (at > 0) o[line.slice(0, at)] = line.slice(at + 1).trim();
    });
    return o.contract === "1" ? o : null;
  }

  /* {rows: [[name, value, class]], notes: [text]}, or null when the reader gave nothing usable. */
  function view(text, lang) {
    var o = parse(text), T = TEXT[lang === "ru" ? "ru" : "en"];
    if (!o) return null;
    var rows = PARTS.map(function (p) {
      var state = o[p[0] + ".state"] || "unknown", word = T[state] || T.unknown;
      if (p[0] === "kernel") word = state === "enabled" ? T.kernel_on : state === "absent" ? T.kernel_absent : word;
      var version = o[p[0] + ".version"];
      return [p[1], version ? version + " · " + word : word, CLASS[state] || ""];
    });
    var notes = (o.notes || "").split(" ").filter(function (n) { return n && T[n]; }).map(function (n) { return T[n]; });
    if (o.reboot === "1") notes.push(T.reboot);
    return { rows: rows, notes: notes };
  }

  /* Fills `body` and shows `card`; the card stays hidden without a usable output. */
  function paint(card, body, text, lang) {
    var v = view(text, lang);
    card.hidden = !v;
    body.textContent = "";
    if (!v) return;
    function add(parent, tag, cls, value) {
      var el = document.createElement(tag);
      el.className = cls;
      if (value) el.textContent = value;
      parent.appendChild(el);
      return el;
    }
    v.rows.forEach(function (r) {
      var row = add(body, "div", "kv");
      add(row, "span", "k", r[0]);
      add(row, "span", "v " + r[2], r[1]);
    });
    v.notes.forEach(function (n) { add(body, "div", "note", n); });
  }

  return { parse: parse, view: view, paint: paint };
})();
