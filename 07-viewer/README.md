# 07 — Offline Mach-X 3-D Viewer

Interactive Three.js Engineering Inspector ([`viewer/`](../viewer/)) with zero external CDN dependencies:

- **Launch locally:** `python scripts/serve_viewer.py` → open <http://127.0.0.1:28767/viewer/>
- **Tabs & Modes:**
  - **Model:** Orbit, cart/pendulum sliders, simulated swing-up playback, burst view, X-ray frame, belt-plane section cut, fasteners, 600 P/R encoder toggle, and `v0` as-built findings.
  - **Parts:** Filterable PLA / PETG / Hardware inspector with masses and specifications.
  - **Control:** Dynamics summary, `12/12` gate badges, and simulated swing-up chart.
  - **Plates:** Interactive 3-D bed preview for all 7 Kobra S1 plates + `.3mf` downloads.
  - **PCB & Jig:** Lazy-loaded 3-D view of `pendulum_pcb.stl` (flip solder/component), exploded 2-stage slitting jig, burnisher, and the embedded 6-step animated copper-tape walkthrough ([`viewer/pcb_guide.html`](../viewer/pcb_guide.html)).
  - **Checklist:** Persistent browser build checklist with `?` flagging and report export.
  - **Digital Twin (Live Serial):** Real-time 3-D mirror of the physical Arduino at 115200 baud (25 Hz CSV telemetry in both running and idle states), connecting via browser **Web Serial API** (Chrome/Edge, works locally and on GitHub Pages), the built-in **local serial bridge** in `scripts/serve_viewer.py` (`/api/serial/*`, works in any browser), or **Virtual Demo** mode; includes live floating HUD, 10 s scrolling oscilloscope (`θ`, `x`, `u`, balance shading), one-click Arduino command deck (`i`, `m`, `t`, `o`, `h`, `c`, `d`, `f`, `−`/`+`, `r`, `s` + Spacebar emergency stop), serial console, and CSV recording export.
- **Manifest & Capture:** [`scripts/make_viewer.py`](../scripts/make_viewer.py) generates [`viewer/manifest.json`](../viewer/manifest.json); [`scripts/capture.py`](../scripts/capture.py) renders [`renders/`](../renders/).
