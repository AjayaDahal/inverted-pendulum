# Toolchain & Reproducible Commands

Run all commands from the repository root using the `uv` environment (`requirements.txt`):

| Task | Command |
|---|---|
| **Full mechanical rebuild + slice + sim + gate** | `PENDULUM_SLICER=/usr/bin/AnycubicSlicerNext uv run --with-requirements requirements.txt python scripts/build_all.py` |
| **Verification gate (no slicer)** | `uv run --with-requirements requirements.txt python scripts/check_parts.py --no-gcode` |
| **Full verification gate (with G-code `air` & `files`)** | `uv run --with-requirements requirements.txt python scripts/check_parts.py` |
| **Tune LQR / swing-up controller** | `uv run --with-requirements requirements.txt python scripts/tune_controller.py` |
| **Rebuild copper-tape PCB, jig, renders, S1 & X 3MFs** | `PENDULUM_SLICER=/usr/bin/AnycubicSlicerNext uv run --with-requirements requirements.txt python scripts/make_pcb.py` |
| **Launch local offline 3-D viewer (`127.0.0.1:28767`)** | `python scripts/serve_viewer.py` |
| **Re-capture headless viewer renders & GIFs** | `python scripts/capture.py` |
