# 00 — Project Management (Inverted Pendulum v1.1)

Program governance, requirements (`RIP-01…12`), architecture decisions (`DIP-01…08`), verification gate (`check_parts.py`), premortem (`P1–P19`, `R1–R16`, `PCB-1…16`, `SW-1…5`, `Q1–Q24`), and toolchain — organized to match the Mach-X engineering standard.

| Document | Purpose |
|---|---|
| [STATUS.md](STATUS.md) | Current program status: `12/12` gate PASS, printed mechanics + PETG copper-tape PCB, and the bring-up on the machine (open: `P18`) |
| [REQUIREMENTS.md](REQUIREMENTS.md) | Formal requirements (`RIP-01…12`) traced to automated verification checks |
| [DECISIONS.md](DECISIONS.md) | Key mechanical, electronics, and firmware design decisions (`DIP-01…08`) |
| [PREMORTEM.md](PREMORTEM.md) | Index of machine premortem (`P1–P19`), print audit (`R1–R16`), PCB premortem (`PCB-1…16`), origin-switch premortem (`SW-1…5`), and the independent premortem of 2026-12-04 (`Q1–Q24`) |
| [TOOLCHAIN.md](TOOLCHAIN.md) | Deterministic build pipeline (`params.py` → STLs → 3MF/G-code → `pcb/` → `viewer/` → gate) |
| [BOM.md](../BOM.md) | Full bill of materials (printed parts, existing machine hardware, fasteners) |
| [DESIGN.md](../DESIGN.md) | Detailed mechanical, control, and firmware specification |
| [REPORT.md](../REPORT.md) | As-built (`v0`) audit, measurements (`M1–M7`), and premortem (`P1–P19`, `R1–R16`, `SW-1…5`, `Q1–Q24`) |
| [tracker.md](../tracker.md) | Print list, masses, times, and build status |
