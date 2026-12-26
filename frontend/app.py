"""Phase 10: Streamlit Healthcare Dashboard for VLSI-Based Sleep Apnea Detection."""

from __future__ import annotations

import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from scipy import signal
import streamlit as st
import wfdb

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "python"))

from qrs_reference import detect_variant_a, load_selected_filter

st.set_page_config(page_title="VLSI Sleep Apnea Detection", layout="wide")
st.title("VLSI-Based Sleep Apnea Detection System (ECG + Verilog HDL)")
st.info(
    "**Educational Prototype Disclaimer:** This system is an educational hardware-software co-design prototype, "
    "not a clinically validated medical diagnostic device. ECG-based apnea screening is indirect."
)

proc_dir = ROOT / "dataset" / "processed"
raw_dir = ROOT / "dataset" / "raw"
metrics_dir = ROOT / "results" / "metrics"

win_df = pd.read_csv(proc_dir / "window_index.csv")
clf_ref = json.loads((proc_dir / "classifier_reference.json").read_text(encoding="utf-8"))
b_filt = load_selected_filter(proc_dir)

st.sidebar.header("ECG Record Selection")
records = sorted(win_df["record_id"].unique())
sel_rec = st.sidebar.selectbox("PhysioNet Record", records, index=0)
rec_mins = win_df[win_df["record_id"] == sel_rec]["minute_idx"].tolist()
sel_min = st.sidebar.selectbox("Minute Window (60 s)", rec_mins, index=0)

row = win_df[(win_df["record_id"] == sel_rec) & (win_df["minute_idx"] == sel_min)].iloc[0]
start, end = int(row["start_sample"]), int(row["end_sample"])
raw_sig = wfdb.rdrecord(str(raw_dir / sel_rec), sampfrom=start, sampto=end).p_signal[:, 0]
filt_sig = signal.lfilter(b_filt, [1.0], raw_sig)
peaks, _, _ = detect_variant_a(filt_sig, refr_samples=25, thresh_scale=0.35)

t = np.arange(len(raw_sig)) / 100.0
c1, c2 = st.columns(2)
with c1:
    fig_raw = go.Figure()
    fig_raw.add_trace(go.Scatter(x=t, y=raw_sig, name="Raw ECG", line=dict(width=1)))
    fig_raw.update_layout(title="Raw ECG Waveform (60 s @ 100 Hz)", xaxis_title="Time (s)", yaxis_title="mV", height=320)
    st.plotly_chart(fig_raw, use_container_width=True)

with c2:
    fig_filt = go.Figure()
    fig_filt.add_trace(go.Scatter(x=t, y=filt_sig, name="Filtered ECG (5-15 Hz)", line=dict(width=1, color="crimson")))
    fig_filt.add_trace(go.Scatter(x=peaks / 100.0, y=filt_sig[peaks], mode="markers", name="R-Peaks", marker=dict(color="black", size=6)))
    fig_filt.update_layout(title="Filtered ECG & Detected R-Peaks", xaxis_title="Time (s)", yaxis_title="mV", height=320)
    st.plotly_chart(fig_filt, use_container_width=True)

if row["flatline_flag"] or len(peaks) < 6:
    st.error("Classification: **Invalid Signal** (flatline or < 5 valid RR intervals)")
    mean_rr = sdnn = rmssd = hr_bpm = 0.0
    rr_ms = np.array([])
else:
    drr = np.diff(peaks)
    rr_ms = drr[(drr >= 30) & (drr <= 200)] * 10.0
    mean_rr = float(np.mean(rr_ms))
    sdnn = float(np.std(rr_ms, ddof=1))
    rmssd = float(np.sqrt(np.mean(np.diff(rr_ms) ** 2)))
    hr_bpm = 60000.0 / mean_rr

    x_clip = np.clip([mean_rr, sdnn, rmssd], clf_ref["clip_p1_bounds"], clf_ref["clip_p99_bounds"])
    x_std = (x_clip - np.array(clf_ref["scaler_mean"])) / np.array(clf_ref["scaler_scale"])
    prob = float(1.0 / (1.0 + np.exp(-(x_std @ np.array(clf_ref["weights_standardized"]) + clf_ref["bias_standardized"]))))
    pred_lbl = "Possible Apnea" if prob >= clf_ref["prob_threshold"] else "Normal"

    if pred_lbl == "Possible Apnea":
        st.warning(f"Classification: **{pred_lbl}** (Prob = {prob:.3f} | Ground Truth = {row['label']})")
    else:
        st.success(f"Classification: **{pred_lbl}** (Prob = {prob:.3f} | Ground Truth = {row['label']})")

m1, m2, m3, m4 = st.columns(4)
m1.metric("Heart Rate", f"{hr_bpm:.1f} BPM")
m2.metric("Mean RR", f"{mean_rr:.1f} ms")
m3.metric("SDNN", f"{sdnn:.1f} ms")
m4.metric("RMSSD", f"{rmssd:.1f} ms")

if len(rr_ms) > 0:
    fig_rr = go.Figure(go.Scatter(y=rr_ms, mode="lines+markers", name="RR (ms)"))
    fig_rr.update_layout(title="RR Interval Tachogram", xaxis_title="Beat Index", yaxis_title="RR (ms)", height=260)
    st.plotly_chart(fig_rr, use_container_width=True)

st.subheader("Model & Hardware Verification Summary")
comp_df = pd.read_csv(metrics_dir / "classifier_comparison.csv")
st.dataframe(comp_df, use_container_width=True)

report_json = json.dumps(
    {"record_id": sel_rec, "minute_idx": int(sel_min), "mean_rr_ms": round(mean_rr, 2), "sdnn_ms": round(sdnn, 2), "rmssd_ms": round(rmssd, 2)},
    indent=2,
)
st.download_button("Download Window Analysis (JSON)", data=report_json, file_name=f"{sel_rec}_min{sel_min}_analysis.json", mime="application/json")
