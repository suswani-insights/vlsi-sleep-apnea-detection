`timescale 1ns/1ps
module hrv_features (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        calc_en,
    input  wire [11:0] rr_interval_ms,
    input  wire        rr_valid,
    input  wire        window_done,
    output reg  [11:0] mean_rr,
    output reg  [11:0] sdnn_val,
    output reg  [11:0] rmssd_val,
    output reg         hrv_valid,
    output reg         invalid_signal_flag
);
    reg [31:0] sum_rr;
    reg [39:0] sum_rr_sq;
    reg [39:0] sum_diff_sq;
    reg [11:0] prev_rr;
    reg [7:0]  beat_cnt;
    reg        has_prev;

    wire signed [12:0] diff_rr;
    wire        [23:0] diff_sq;
    wire        [23:0] rr_sq;

    assign diff_rr = $signed({1'b0, rr_interval_ms}) - $signed({1'b0, prev_rr});
    assign diff_sq = diff_rr * diff_rr;
    assign rr_sq   = rr_interval_ms * rr_interval_ms;

    // Integer square root helper function (Verilog-2001)
    function [11:0] isqrt32;
        input [31:0] val;
        integer k;
        reg [31:0] res, bit_mask, temp;
        begin
            res = 32'd0;
            bit_mask = 32'h40000000;
            for (k = 0; k < 16; k = k + 1) begin
                temp = res + bit_mask;
                if (val >= temp) begin
                    val = val - temp;
                    res = (res >> 1) + bit_mask;
                end else begin
                    res = res >> 1;
                end
                bit_mask = bit_mask >> 2;
            end
            isqrt32 = (res > 32'd4095) ? 12'd4095 : res[11:0];
        end
    endfunction

    reg [31:0] mean_tmp, var_tmp, rmssd_tmp;

    always @(posedge clk) begin
        if (!rst_n) begin
            sum_rr              <= 32'd0;
            sum_rr_sq           <= 40'd0;
            sum_diff_sq         <= 40'd0;
            prev_rr             <= 12'd0;
            beat_cnt            <= 8'd0;
            has_prev            <= 1'b0;
            mean_rr             <= 12'd0;
            sdnn_val            <= 12'd0;
            rmssd_val           <= 12'd0;
            hrv_valid           <= 1'b0;
            invalid_signal_flag <= 1'b0;
        end else if (rr_valid) begin
            sum_rr    <= sum_rr + {20'd0, rr_interval_ms};
            sum_rr_sq <= sum_rr_sq + {16'd0, rr_sq};
            if (has_prev)
                sum_diff_sq <= sum_diff_sq + {16'd0, diff_sq};
            prev_rr   <= rr_interval_ms;
            has_prev  <= 1'b1;
            beat_cnt  <= beat_cnt + 8'd1;
            hrv_valid <= 1'b0;
        end else if (calc_en && window_done) begin
            if (beat_cnt < 8'd5) begin
                mean_rr             <= 12'd0;
                sdnn_val            <= 12'd0;
                rmssd_val           <= 12'd0;
                invalid_signal_flag <= 1'b1;
                hrv_valid           <= 1'b1;
            end else begin
                mean_tmp  = sum_rr / beat_cnt;
                var_tmp   = (sum_rr_sq / beat_cnt) - (mean_tmp * mean_tmp);
                rmssd_tmp = sum_diff_sq / (beat_cnt - 8'd1);
                mean_rr             <= (mean_tmp > 32'd4095) ? 12'd4095 : mean_tmp[11:0];
                sdnn_val            <= isqrt32(var_tmp);
                rmssd_val           <= isqrt32(rmssd_tmp);
                invalid_signal_flag <= 1'b0;
                hrv_valid           <= 1'b1;
            end
        end else begin
            hrv_valid <= 1'b0;
        end
    end
endmodule
