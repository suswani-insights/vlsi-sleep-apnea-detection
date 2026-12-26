`timescale 1ns/1ps
module ecg_filter (
    input  wire               clk,
    input  wire               rst_n,
    input  wire               enable,
    input  wire signed [15:0] ecg_data_in,
    input  wire               data_valid,
    output reg  signed [15:0] filtered_ecg,
    output reg                filter_valid
);
    // 15-tap causal FIR bandpass (5-15 Hz @ 100 Hz), Q1.14 coefficients
    reg signed [15:0] x [0:14];
    integer i;

    wire signed [35:0] acc;
    wire signed [35:0] scaled;

    assign acc =
        (x[0]  + x[14]) * (-36'sd45)   +
        (x[1]  + x[13]) * (-36'sd252)  +
        (x[2]  + x[12]) * (-36'sd794)  +
        (x[3]  + x[11]) * (-36'sd1320) +
        (x[4]  + x[10]) * (-36'sd839)  +
        (x[5]  + x[9])  * ( 36'sd1177) +
        (x[6]  + x[8])  * ( 36'sd3741) +
        (x[7])          * ( 36'sd4925);

    assign scaled = acc >>> 14;

    always @(posedge clk) begin
        if (!rst_n) begin
            for (i = 0; i < 15; i = i + 1)
                x[i] <= 16'sd0;
            filtered_ecg <= 16'sd0;
            filter_valid <= 1'b0;
        end else if (enable && data_valid) begin
            for (i = 14; i > 0; i = i - 1)
                x[i] <= x[i - 1];
            x[0] <= ecg_data_in;

            // Saturate to signed 16-bit
            if (scaled > 36'sd32767)
                filtered_ecg <= 16'sd32767;
            else if (scaled < -36'sd32768)
                filtered_ecg <= -16'sd32768;
            else
                filtered_ecg <= scaled[15:0];

            filter_valid <= 1'b1;
        end else begin
            filter_valid <= 1'b0;
        end
    end
endmodule
