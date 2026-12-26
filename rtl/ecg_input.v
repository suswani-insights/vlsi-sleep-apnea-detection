`timescale 1ns/1ps
module ecg_input (
    input  wire               clk,
    input  wire               rst_n,
    input  wire               start,
    input  wire signed [15:0] sample_in,
    input  wire               sample_valid,
    output reg  signed [15:0] ecg_data_out,
    output reg                data_valid,
    output wire               ready_out,
    output reg         [12:0] sample_count,
    output reg                window_done
);
    localparam [12:0] MAX_SAMPLES = 13'd6000;

    assign ready_out = rst_n && start && !window_done;

    always @(posedge clk) begin
        if (!rst_n) begin
            ecg_data_out <= 16'sd0;
            data_valid   <= 1'b0;
            sample_count <= 13'd0;
            window_done  <= 1'b0;
        end else if (!start) begin
            data_valid   <= 1'b0;
            sample_count <= 13'd0;
            window_done  <= 1'b0;
        end else if (sample_valid && !window_done) begin
            ecg_data_out <= sample_in;
            data_valid   <= 1'b1;
            if (sample_count == MAX_SAMPLES - 13'd1) begin
                sample_count <= MAX_SAMPLES;
                window_done  <= 1'b1;
            end else begin
                sample_count <= sample_count + 13'd1;
            end
        end else begin
            data_valid <= 1'b0;
        end
    end
endmodule
