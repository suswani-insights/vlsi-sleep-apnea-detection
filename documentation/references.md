# Scientific References and Official Documentation

All references listed below are genuine, verified scientific publications and official tool/dataset documentation.

## 1. Datasets & Biomedical Foundations
1. **Penzel, T., Moody, G. B., Mark, R. G., Goldberger, A. L., & Peter, J. H. (2000).**
   - *Title:* The Apnea-ECG Database.
   - *Publication:* Computers in Cardiology 2000, Vol. 27, pp. 255–258.
   - *URL:* https://physionet.org/content/apnea-ecg/1.0.0/
   - *Relevance:* Primary dataset source providing 100 Hz single-lead ECG recordings and minute-level apnea annotations.

2. **Goldberger, A. L., Amaral, L. A., Glass, L., Hausdorff, J. M., Ivanov, P. C., Mark, R. G., Mietus, J. E., Moody, G. B., Peng, C. K., & Stanley, H. E. (2000).**
   - *Title:* PhysioBank, PhysioToolkit, and PhysioNet: Components of a New Research Resource for Complex Physiologic Signals.
   - *Publication:* Circulation, 101(23), e215–e220.
   - *URL:* https://physionet.org/
   - *Relevance:* Official platform hosting the Apnea-ECG database and WFDB signal-processing standards.

## 2. QRS Detection & HRV Standards
3. **Pan, J., & Tompkins, W. J. (1985).**
   - *Title:* A Real-Time QRS Detection Algorithm.
   - *Publication:* IEEE Transactions on Biomedical Engineering, BME-32(3), 230–236.
   - *DOI:* 10.1109/TBME.1985.325532
   - *Relevance:* Foundational real-time QRS/R-peak detection pipeline (bandpass filter, derivative, squaring, moving-window integration, adaptive thresholding) suitable for both Python reference and Verilog hardware.

4. **Task Force of the European Society of Cardiology and the North American Society of Pacing and Electrophysiology (1996).**
   - *Title:* Heart Rate Variability: Standards of Measurement, Physiological Interpretation, and Clinical Use.
   - *Publication:* Circulation, 93(5), 1043–1065 (also European Heart Journal, 17(3), 354–381).
   - *Relevance:* Defines standard time-domain HRV metrics (`Mean RR`, `SDNN`, `RMSSD`) used in this project.

## 3. Official Tool Documentation
5. **WFDB Python Package:** https://wfdb.readthedocs.io/ — Official library for reading PhysioNet `.dat`, `.hea`, and `.apn` files.
6. **SciPy Signal Processing:** https://docs.scipy.org/doc/scipy/reference/signal.html — Digital filter design and signal processing reference.
7. **Scikit-learn:** https://scikit-learn.org/ — Lightweight machine learning classifiers and evaluation metrics.
8. **Streamlit:** https://docs.streamlit.io/ — Python framework for the interactive healthcare dashboard.
9. **Icarus Verilog:** https://steveicarus.github.io/iverilog/ — Open-source Verilog simulation and compilation tool.
10. **GTKWave:** https://gtkwave.sourceforge.net/ — Open-source VCD waveform viewer.
11. **Yosys Open SYnthesis Suite:** https://yosyshq.net/yosys/ — Open-source RTL synthesis framework.
