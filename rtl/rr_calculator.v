`timescale 1ns/1ps
module rr_calculator (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        enable,
    input  wire        r_peak_pulse,
    input  wire        sample_tick,
    output reg  [11:0] rr_interval_ms,
    output reg         rr_valid,
    output reg         invalid_rr_flag
);
    localparam [11:0] MIN_RR_SAMPLES = 12'd30;  // 300 ms
    localparam [11:0] MAX_RR_SAMPLES = 12'd200; // 2000 ms

    reg [11:0] sample_cnt;
    reg        first_peak_seen;

    always @(posedge clk) begin
        if (!rst_n) begin
            sample_cnt      <= 12'd0;
            first_peak_seen <= 1'b0;
            rr_interval_ms  <= 12'd0;
            rr_valid        <= 1'b0;
            invalid_rr_flag <= 1'b0;
        end else if (enable && sample_tick) begin
            if (r_peak_pulse) begin
                if (!first_peak_seen) begin
                    first_peak_seen <= 1'b1;
                    rr_valid        <= 1'b0;
                    invalid_rr_flag <= 1'b0;
                end else if (sample_cnt >= MIN_RR_SAMPLES && sample_cnt <= MAX_RR_SAMPLES) begin
                    rr_interval_ms  <= (sample_cnt << 3) + (sample_cnt << 1); // * 10 ms
                    rr_valid        <= 1'b1;
                    invalid_rr_flag <= 1'b0;
                end else begin
                    rr_interval_ms  <= 12'd0;
                    rr_valid        <= 1'b0;
                    invalid_rr_flag <= 1'b1;
                end
                sample_cnt <= 12'd1;
            end else begin
                rr_valid        <= 1'b0;
                invalid_rr_flag <= 1'b0;
                if (sample_cnt < 12'd4095)
                    sample_cnt <= sample_cnt + 12'd1;
            end
        end else begin
            rr_valid        <= 1'b0;
            invalid_rr_flag <= 1'b0;
        end
    end
endmodule
