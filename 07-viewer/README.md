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
- **Manifest & Capture:** [`scripts/make_viewer.py`](../scripts/make_viewer.py) generates [`viewer/manifest.json`](../viewer/manifest.json); [`scripts/capture.py`](../scripts/capture.py) renders [`renders/`](../renders/).
