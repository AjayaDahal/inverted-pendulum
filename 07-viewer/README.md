# 07 — Offline 3-D viewer

Interactive three.js engineering viewer ([`viewer/`](../viewer/)) with no CDN dependency. It follows
Viewer Standard v1, the same shell, tab names, Model and Parts controls, part inspector and keyboard
shortcuts as every other project viewer (`Mach-X/08-viewer/VIEWER_STANDARD.md` in the Mach-X repository).

- **Launch locally:** `python scripts/serve_viewer.py` → open <http://127.0.0.1:28767/viewer/>
- **Tabs:**
  - **Model:** camera views, color modes (reference, PLA / PETG / hardware, by assembly group), cart and pendulum sliders, simulated swing-up, explode, section cuts (belt plane, across the rails), part labels, X-ray, turntable, fasteners, the angle sensor (the 600 P/R encoder that is fitted, on at load; off shows the AS5600), and the `v0` as-built findings.
  - **Parts:** filterable PLA / PETG / hardware list; click a part to inspect, isolate, hide, see it on its print plate or download its STL.
  - **Checks:** dynamics summary and the gate's result, read from `viewer/gate.json`, which `scripts/check_parts.py` writes on every run (nothing typed in).
  - **Print:** 3-D bed preview of all 7 Kobra S1 plates and the `.3mf` downloads.
  - **PCB & Jig:** Lazy-loaded 3-D view of `pendulum_pcb.stl` (flip solder/component), exploded 2-stage slitting jig, burnisher, and the embedded 6-step animated copper-tape walkthrough ([`viewer/pcb_guide.html`](../viewer/pcb_guide.html)).
  - **Renders:** the simulated swing-up chart and renders.
  - **Checklist:** build checklist saved in the browser, with `?` flagging and a report to copy; progress shows on the tab.
  - **Digital Twin (Live Serial):** Real-time 3-D mirror of the physical Arduino at 115200 baud (25 Hz CSV telemetry in both running and idle states), connecting via browser **Web Serial API** (Chrome/Edge, works locally and on GitHub Pages), the built-in **local serial bridge** in `scripts/serve_viewer.py` (`/api/serial/*`, works in any browser), or **Virtual Demo** mode; includes live floating HUD, 10 s scrolling oscilloscope (`θ`, `x`, `u`, balance shading), one-click Arduino command deck (`i`, `m`, `t`, `o`, `h`, `c`, `d`, `f`, `−`/`+`, `r`, `s` + Spacebar emergency stop), serial console, and CSV recording export.
- **Keys:** `?` lists them; `1`–`8` tabs, `L` labels, `X` X-ray, `C` next section cut, `E` explode, `T` turntable, `R` reset, `P` PNG screenshot; Space stays the emergency stop while the twin is connected.
- **Manifest & Capture:** [`scripts/make_viewer.py`](../scripts/make_viewer.py) generates [`viewer/manifest.json`](../viewer/manifest.json); [`scripts/capture.py`](../scripts/capture.py) renders [`renders/`](../renders/).
- **Files:** `viewer/kit/` is a byte-identical copy of the shared kit (never edited here); `viewer/style.css` holds only this project's rules (the twin, the PCB thumbnails).
- **Check it** (from the folder that holds the projects): `python3 Mach-X/08-viewer/viewer_standard.py test --only inverted-pendulum`
