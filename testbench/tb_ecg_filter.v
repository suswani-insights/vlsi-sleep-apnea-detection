`timescale 1ns/1ps
module tb_ecg_filter;
    reg clk = 0;
    reg rst_n = 0;
    reg enable = 0;
    reg signed [15:0] ecg_data_in = 0;
    reg data_valid = 0;
    wire signed [15:0] filtered_ecg;
    wire filter_valid;

    reg signed [15:0] in_mem [0:255];
    reg signed [15:0] exp_mem [0:255];
    integer i, mismatches = 0;

    ecg_filter dut (
        .clk(clk), .rst_n(rst_n), .enable(enable),
        .ecg_data_in(ecg_data_in), .data_valid(data_valid),
        .filtered_ecg(filtered_ecg), .filter_valid(filter_valid)
    );

    always #5 clk = ~clk;

    initial begin
        $dumpfile("simulation/waveforms/tb_ecg_filter.vcd");
        $dumpvars(0, tb_ecg_filter);
        $readmemh("simulation/input_vectors/ecg_normal_256.hex", in_mem);
        $readmemh("simulation/expected_outputs/fir_normal_256.hex", exp_mem);
        #12 rst_n = 1; enable = 1;
        for (i = 0; i < 256; i = i + 1) begin
            @(negedge clk);
            ecg_data_in = in_mem[i];
            data_valid = 1;
            @(posedge clk);
            #1;
            if (i > 0 && filter_valid) begin
                if (filtered_ecg !== exp_mem[i - 1])
                    mismatches = mismatches + 1;
            end
        end
        #20;
        if (mismatches == 0) $display("PASS: tb_ecg_filter (0 mismatches)");
        else                 $display("FAIL: tb_ecg_filter (%0d mismatches)", mismatches);
        $finish;
    end
endmodule
