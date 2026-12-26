`timescale 1ns/1ps
module apnea_classifier (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        classify_en,
    input  wire [11:0] mean_rr,
    input  wire [11:0] sdnn_val,
    input  wire [11:0] rmssd_val,
    input  wire        hrv_valid,
    input  wire        invalid_signal_flag,
    output reg  [1:0]  class_out,   // 00=Normal, 01=Possible Apnea, 10=Invalid Signal
    output reg         class_valid
);
    // Folded Q0.16 weights and Q15.16 bias from fixed_point_params.json
    localparam signed [15:0] W1 = -16'sd112;
    localparam signed [15:0] W2 =  16'sd2267;
    localparam signed [15:0] W3 = -16'sd2090;
    localparam signed [31:0] B_EFF = 32'sd27292;

    // Train-fitted p1-p99 clipping bounds
    function [11:0] clip12;
        input [11:0] val, lo, hi;
        begin
            if (val < lo)      clip12 = lo;
            else if (val > hi) clip12 = hi;
            else               clip12 = val;
        end
    endfunction

    wire [11:0] x1_c = clip12(mean_rr,   12'd665, 12'd1219);
    wire [11:0] x2_c = clip12(sdnn_val,  12'd14,  12'd234);
    wire [11:0] x3_c = clip12(rmssd_val, 12'd10,  12'd210);

    wire signed [31:0] score;
    assign score = ($signed({1'b0, x1_c}) * W1) +
                   ($signed({1'b0, x2_c}) * W2) +
                   ($signed({1'b0, x3_c}) * W3) + B_EFF;

    always @(posedge clk) begin
        if (!rst_n) begin
            class_out   <= 2'b00;
            class_valid <= 1'b0;
        end else if (classify_en && hrv_valid) begin
            if (invalid_signal_flag)
                class_out <= 2'b10; // Invalid Signal
            else if (score >= 32'sd0)
                class_out <= 2'b01; // Possible Apnea
            else
                class_out <= 2'b00; // Normal
            class_valid <= 1'b1;
        end else begin
            class_valid <= 1'b0;
        end
    end
endmodule
