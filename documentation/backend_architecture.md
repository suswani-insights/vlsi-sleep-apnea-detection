# Python Backend Architecture

## 1. Purpose
The Python backend serves three roles:
1. **Algorithmic Reference:** Floating-point DSP and lightweight ML development.
2. **Hardware Co-Design Bridge:** Fixed-point quantization, test-vector generation, and RTL output verification.
3. **Dashboard Engine:** Serving processed signals, metrics, and comparison results to the Streamlit frontend.

## 2. Planned Modules (`python/`)
- `load_ecg.py`: Loads PhysioNet `.dat`, `.hea`, and `.apn` files using `wfdb` and aligns 1-minute windows with labels.
- `visualize_ecg.py`: Generates diagnostic plots for raw/filtered ECG, R-peaks, and RR intervals.
- `preprocessing.py`: Implements baseline wander removal and bandpass filtering (`5–15 Hz` or tuned range).
- `qrs_reference.py`: Implements the Pan-Tompkins-inspired R-peak detection reference algorithm.
- `rr_calculation.py`: Computes RR intervals (in samples and ms) and rejects physiologically invalid intervals.
- `feature_extraction.py`: Computes time-domain HRV features (`Mean RR`, `SDNN`, `RMSSD`).
- `train_classifier.py`: Trains lightweight ML classifiers (e.g., Logistic Regression, Linear SVM, Decision Tree) using patient-wise splitting.
- `evaluation.py`: Computes accuracy, precision, recall, F1-score, specificity, and confusion matrices.
- `fixed_point_reference.py`: Converts floating-point signals, filter coefficients, and classifier weights to fixed-point integers, exports `.hex`/`.txt` test vectors, and compares Python fixed-point outputs against Verilog simulation logs.

## 3. Python Packages & Their Roles
| Package | Purpose |
| :--- | :--- |
| **NumPy** | Fast array operations and fixed-point integer arithmetic simulation |
| **Pandas** | Tabular management of HRV features, window labels, and evaluation logs |
| **SciPy** | Digital filter design (`butter`, `firwin`, `lfilter`) and signal processing |
| **Matplotlib** | Publication-quality static plots for documentation and reports |
| **Scikit-learn** | Lightweight classifier training, cross-validation, and metrics |
| **WFDB** | Official PhysioNet library for reading Apnea-ECG records and annotations |
| **Streamlit** | Interactive web dashboard framework |
| **Plotly** | Interactive, zoomable ECG and HRV visualizations |
