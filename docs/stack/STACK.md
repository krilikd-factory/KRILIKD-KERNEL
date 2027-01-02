# KRILIKD FACTORY stack contract (version 1)

Five projects work as one system, and each works alone. `krilikd_stack.sh` lets any of them see
the others: it prints which parts are on the phone, which state they are in and who owns a
setting that more than one of them could write.

- The original is `docs/stack/krilikd_stack.sh` in this repository. Modules ship a byte-identical
  copy, so none of them depends on another being installed:

| Project | Copy | Shown in |
|---|---|---|
| KriSUSFS | `krilikd_stack.sh` | WebUI, status tab |
| KRINTEGRITY | `lib/krilikd_stack.sh` | WebUI, device tab; copied diagnostics |
| AutoSystemBoost | `runtime/krilikd_stack.sh` | `asbdiag` header |
| KriZygisk | `krilikd_stack.sh` | Action status |

- `krilikd_stack.js` is the WebUI card, shared the same way by KriSUSFS and KRINTEGRITY (`webroot/krilikd_stack.js`).
- `krilikd_ui.css` and `krilikd_ui.js` are the look and the theme switch the WebUIs of KriZygisk, KriSUSFS and
  KRINTEGRITY share (`krilikd_ui.css` and `krilikd_ui.js` next to each `index.html`); see "WebUI look" below.
- Each module's CI compares its copy with the original. Change the original first, then the copies.
- It only reads files. It is run as a process (`sh krilikd_stack.sh`), never sourced.

## Output

| Key | Values |
|---|---|
| `contract` | `1` |
| `kernel.state` | `enabled`: a trusted `/sys/kernel/krilikd/caps`; `untrusted`: the file breaks the rules of `krilikd-caps.md`; `absent`: another kernel, or a KRILIKD build older than the file |
| `kernel.tokens`, `kernel.stack_id` | From caps, only with `kernel.state=enabled` |
| `susfs` | `kernel`, `none`, or `unknown` when caps cannot tell |
| `<part>.state` | `<part>` is `krisusfs`, `krizygisk`, `krintegrity`, `asb`. `absent`, `pending` (installed, first boot still to come), `removing`, `disabled`, `enabled` |
| `<part>.id`, `.version`, `.code` | Module folder, `version`, `versionCode`; absent parts have none. A value with unexpected characters is empty |
| `zygisk` | Enabled Zygisk implementations, `none`, or `unknown` with Magisk (its built-in Zygisk is a database setting) |
| `owner.props` | Who writes system properties: `krintegrity`, `specter`, `playintegrityfork`, else `krisusfs`, else `none` |
| `owner.unmount` | Who sets the root manager's `kernel_umount`: `krizygisk` when its `module.prop` declares it, else `krisusfs`, else `none` |
| `owner.phantom_limit` | `asb`, else `krisusfs`, else `none` |
| `reboot` | `1` when an install, update or removal waits for a reboot |
| `notes` | Codes below, one space apart, or empty |

| Note | Meaning |
|---|---|
| `krisusfs_twice` | KriSUSFS and its former id `krisufs` are both enabled |
| `two_zygisk` | More than one Zygisk implementation is enabled |
| `no_zygisk` | KRINTEGRITY is enabled and no Zygisk implementation is |
| `no_susfs` | KriSUSFS is enabled on a KRILIKD kernel built without SUSFS |

`enabled` means the module is installed and not switched off. It does not prove that the module
is doing its work in this boot; that is in each module's own status.

An `owner.*` line says which module has the right to write a setting, not that it wrote it.

## Rules for readers

- A missing, failing or unknown output is not an error: the module goes on alone.
- Accept `contract` 1, ignore unknown keys, states and notes. New ones are added without a version
  change; removing one or changing its meaning raises `contract`.
- Use the output for display and diagnostics. A boot script must not wait for another module.

## WebUI look

KriZygisk's black canvas and controls with the masonic layer of KriSUSFS and KRINTEGRITY: one set of
colours, materials and movements, and each module keeps its own mark, seal and layout.

- Order in `<head>`: `krilikd_ui.js` (no `defer`, `data-key` names the module's localStorage key),
  the module's `style.css`, then `krilikd_ui.css`.
- Two switches: theme (`html[data-theme]`, `dark` or `light`) and Liquid Glass (`html[data-glass]`) over
  either. Stored as `dark`, `light`, `glass` or `glass-light`.
- Classes the module puts on its elements: `kui-header`, `kui-logo`, `kui-name`, `kui-slogan`, `kui-btn` (header
  button), `kui-button` (with `primary` or `danger`), `kui-menu`. Shared names used as they are: `card`, `card-rule`,
  `hero` with `tone-ok|ready|warn|down`, `switch`, `segmented`, `tabbar`, `tab-ico`, `tab-label`, `toast`, `sheet`, `view`.
- A module's `style.css` holds layout and its own parts, takes colours from the shared tokens and does
  not restyle the names above.
- One column: `--side` and `--column` set the side edges of header, cards, tab bar and windows. The tab bar is
  never wider than the cards above it; `kui-page` goes on the element that holds the views (`main`).
- Motion uses opacity and transform, ends by itself, and is off with reduced motion. No timers.
- Cost: no `backdrop-filter`, no CSS mask or filter on a card, a bar or a window. Glass is painted as gradients of
  a fixed height, so a tall card costs what a short one does. Rows of long pages get `content-visibility:auto`.
  Endless animations only move whole elements by transform or opacity, never parts inside an SVG or a
  background position: those repaint the page on every frame. A page switch measures nothing.
