`timescale 1ns/1ps
module qrs_detector (
    input  wire               clk,
    input  wire               rst_n,
    input  wire               enable,
    input  wire signed [15:0] filtered_ecg,
    input  wire               filter_valid,
    output reg                r_peak_pulse,
    output reg                qrs_valid
);
    localparam [4:0] REFR_SAMPLES = 5'd25; // 250 ms @ 100 Hz

    reg signed [15:0] prev_sample;
    reg        [31:0] env_d1, env_d2;
    reg        [31:0] peak_est;
    reg        [4:0]  refr_cnt;

    wire signed [16:0] diff_w;
    wire        [31:0] env_w;
    wire        [31:0] thresh_w;

    assign diff_w   = filtered_ecg - prev_sample;
    assign env_w    = diff_w * diff_w;
    assign thresh_w = (peak_est >> 2) + (peak_est >> 3); // ~0.375 * peak_est

    always @(posedge clk) begin
        if (!rst_n) begin
            prev_sample  <= 16'sd0;
            env_d1       <= 32'd0;
            env_d2       <= 32'd0;
            peak_est     <= 32'd1000;
            refr_cnt     <= 5'd0;
            r_peak_pulse <= 1'b0;
            qrs_valid    <= 1'b0;
        end else if (enable && filter_valid) begin
            prev_sample <= filtered_ecg;
            env_d1      <= env_w;
            env_d2      <= env_d1;

            // Leaky peak estimate
            if (env_w >= peak_est)
                peak_est <= peak_est - (peak_est >> 3) + (env_w >> 3);
            else
                peak_est <= peak_est - (peak_est >> 7) + (env_w >> 7);

            if (refr_cnt > 5'd0) begin
                refr_cnt     <= refr_cnt - 5'd1;
                r_peak_pulse <= 1'b0;
            end else if ((env_d1 > thresh_w) && (env_d1 >= env_d2) && (env_d1 >= env_w)) begin
                r_peak_pulse <= 1'b1;
                refr_cnt     <= REFR_SAMPLES;
            end else begin
                r_peak_pulse <= 1'b0;
            end
            qrs_valid <= 1'b1;
        end else begin
            r_peak_pulse <= 1'b0;
            qrs_valid    <= 1'b0;
        end
    end
endmodule
