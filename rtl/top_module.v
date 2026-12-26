`timescale 1ns/1ps
module top_module (
    input  wire               clk,
    input  wire               rst_n,
    input  wire               start,
    input  wire signed [15:0] sample_in,
    input  wire               sample_valid,
    output wire               ready_out,
    output wire        [1:0]  class_out,
    output wire               class_valid,
    output wire               system_done
);
    wire signed [15:0] ecg_data_out, filtered_ecg;
    wire               data_valid, window_done, filter_valid, r_peak_pulse, qrs_valid;
    wire        [11:0] rr_interval_ms, mean_rr, sdnn_val, rmssd_val;
    wire               rr_valid, invalid_rr_flag, hrv_valid, invalid_signal_flag;
    wire        [2:0]  fsm_state;
    wire               enable_pipeline, calc_hrv, classify_en;

    control_unit u_ctrl (
        .clk(clk), .rst_n(rst_n), .start(start),
        .window_done(window_done), .hrv_valid(hrv_valid), .class_valid(class_valid),
        .state(fsm_state), .enable_pipeline(enable_pipeline),
        .calc_hrv(calc_hrv), .classify_en(classify_en), .system_done(system_done)
    );

    ecg_input u_in (
        .clk(clk), .rst_n(rst_n), .start(start),
        .sample_in(sample_in), .sample_valid(sample_valid),
        .ecg_data_out(ecg_data_out), .data_valid(data_valid),
        .ready_out(ready_out), .sample_count(), .window_done(window_done)
    );

    ecg_filter u_filt (
        .clk(clk), .rst_n(rst_n), .enable(enable_pipeline),
        .ecg_data_in(ecg_data_out), .data_valid(data_valid),
        .filtered_ecg(filtered_ecg), .filter_valid(filter_valid)
    );

    qrs_detector u_qrs (
        .clk(clk), .rst_n(rst_n), .enable(enable_pipeline),
        .filtered_ecg(filtered_ecg), .filter_valid(filter_valid),
        .r_peak_pulse(r_peak_pulse), .qrs_valid(qrs_valid)
    );

    rr_calculator u_rr (
        .clk(clk), .rst_n(rst_n), .enable(enable_pipeline),
        .r_peak_pulse(r_peak_pulse), .sample_tick(qrs_valid),
        .rr_interval_ms(rr_interval_ms), .rr_valid(rr_valid), .invalid_rr_flag(invalid_rr_flag)
    );

    hrv_features u_hrv (
        .clk(clk), .rst_n(rst_n), .calc_en(calc_hrv),
        .rr_interval_ms(rr_interval_ms), .rr_valid(rr_valid), .window_done(window_done),
        .mean_rr(mean_rr), .sdnn_val(sdnn_val), .rmssd_val(rmssd_val),
        .hrv_valid(hrv_valid), .invalid_signal_flag(invalid_signal_flag)
    );

    apnea_classifier u_clf (
        .clk(clk), .rst_n(rst_n), .classify_en(classify_en),
        .mean_rr(mean_rr), .sdnn_val(sdnn_val), .rmssd_val(rmssd_val),
        .hrv_valid(hrv_valid), .invalid_signal_flag(invalid_signal_flag),
        .class_out(class_out), .class_valid(class_valid)
    );
endmodule
