# Viva Q&A Guide (20+ Practical Questions)

1. **What is sleep apnea, and why use ECG?**  
   Sleep apnea is repetitive breathing pauses during sleep. ECG detects it indirectly via cyclic heart-rate variations (bradycardia during apnea, tachycardia on arousal) reflected in RR intervals and HRV.
2. **Is this a clinical diagnostic device?**  
   No. It is an educational hardware-software co-design prototype for indirect screening.
3. **Why did you use a patient-wise split instead of random window splitting?**  
   To prevent data leakage—windows from the same patient share morphology and heart-rate baselines.
4. **Why fixed-point arithmetic instead of floating-point in Verilog?**  
   Floating-point IP consumes huge area and power; fixed-point (`Q1.14`, `Q0.16`) uses simple integer adders, multipliers, and bit-shifts.
5. **How does the 15-tap FIR filter work in `ecg_filter.v`?**  
   It uses symmetric `Q1.14` coefficients, a `36`-bit signed MAC accumulator, arithmetic right-shift (`>>> 14`), and 16-bit saturation.
6. **Why `25` samples for the QRS refractory period?**  
   At `100 Hz`, `25` samples = `250 ms`, preventing double-triggering on T-waves.
7. **How are `Mean RR`, `SDNN`, and `RMSSD` computed?**  
   From valid RR intervals (`300–2000 ms`): average RR, standard deviation of RR, and RMS of successive RR differences.
8. **How does `hrv_features.v` prevent division by zero?**  
   If `beat_cnt < 5`, it skips division and asserts `invalid_signal_flag = 1`.
9. **Why does `hrv_features.v` use the most cells (`24,752` / ~71%)?**  
   Because it implements 32-bit/40-bit integer dividers, squaring multipliers, and a 16-iteration `isqrt32` square-root unit.
10. **How does `apnea_classifier.v` avoid `exp()` and division?**  
    By folding `StandardScaler` and the `0.58` probability threshold into a single integer dot-product: `-112*MeanRR + 2267*SDNN - 2090*RMSSD + 27292 >= 0`.
11. **Why did `a01` min 13 return `class_out=00` in `tb_top_e2e.v`?**  
    Python's fixed-point model also outputs `0` (`score = -38795`) for that window—it is a linear-model false negative, not a hardware mismatch.
12. **What are the 5 states in `control_unit.v`?**  
    `IDLE`, `INPUT_PROCESS`, `FEATURE_EXTRACTION`, `CLASSIFICATION`, `DONE`.
13. **How are `valid`/`ready` handshakes handled?**  
    `ecg_input.v` asserts `ready_out` when `rst_n && start && !window_done` and latches `sample_in` on `sample_valid`.
14. **What happens on a flatline signal?**  
    No R-peaks are detected (`beat_cnt < 5`), so `hrv_features.v` asserts `invalid_signal_flag` and `apnea_classifier.v` outputs `2'b10` (`Invalid Signal`).
15. **Which simulator and synthesizer did you use?**  
    Icarus Verilog `14.0` (`-g2001`), GTKWave for `.vcd` waveforms, and Yosys `0.72+113` for synthesis.
16. **How many flip-flops and total cells did Yosys report?**  
    `34,937` total cells and `612` flip-flops across `top_module`.
17. **What is the group delay of your FIR filter?**  
    `7` samples (`70 ms` at `100 Hz`).
18. **How do you reproduce the unit simulations?**  
    Run `iverilog -g2001 -o simulation/tb_<mod>.vvp rtl/<mod>.v testbench/tb_<mod>.v; vvp simulation/tb_<mod>.vvp`.
19. **How do you reproduce Yosys synthesis?**  
    Run `yosys -p "read_verilog rtl/*.v; synth -top top_module; stat"`.
20. **How do you launch the dashboard?**  
    Run `streamlit run frontend/app.py`.
