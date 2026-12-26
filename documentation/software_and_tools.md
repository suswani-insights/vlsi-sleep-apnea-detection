# Software and Tools Plan

All tools selected for this project are **free and open-source**, requiring no paid licenses, cloud subscriptions, or physical FPGA hardware for initial simulation and synthesis.

## 1. Environment Inspection Results (Phase 1 Check)
During Phase 1 workspace inspection on Windows:
- **Python (`3.13.1`):** Installed and available on PATH.
- **VS Code (`1.141.1`):** Installed and available on PATH.
- **Icarus Verilog (`iverilog`):** *Not detected in system PATH* (needs installation or PATH configuration before Phase 8).
- **GTKWave (`gtkwave`):** *Not detected in system PATH* (usually bundled with Icarus Verilog Windows installer; needs PATH configuration before Phase 8).
- **Yosys (`yosys`):** *Not detected in system PATH* (optional until Phase 11; available via OSS CAD Suite for Windows).

## 2. Tool Roles & Usage Schedule
| Tool | Purpose | Used In |
| :--- | :--- | :--- |
| **VS Code** | Primary IDE for Python, Verilog, and Markdown | All Phases |
| **Python 3.13** | Dataset loading, DSP reference, ML training, test-vector generation, verification | Phases 2–10 |
| **Streamlit + Plotly** | Interactive healthcare dashboard | Phase 10 |
| **Icarus Verilog (`iverilog`/`vvp`)** | Compiling and simulating Verilog RTL & testbenches | Phases 8–10 |
| **GTKWave** | Viewing `.vcd` simulation waveforms for debugging | Phases 8–10 |
| **Yosys** | RTL synthesis and gate-level resource/cell analysis | Phase 11 |
| **Google Colab** | Optional cloud GPU/CPU fallback if local ML training is slow | Optional (Phase 6) |
