`timescale 1ns/1ps
module tb_ecg_input;
    reg clk = 0;
    reg rst_n = 0;
    reg start = 0;
    reg signed [15:0] sample_in = 0;
    reg sample_valid = 0;
    wire signed [15:0] ecg_data_out;
    wire data_valid, ready_out, window_done;
    wire [12:0] sample_count;

    reg signed [15:0] mem [0:255];
    integer i, mismatches = 0;

    ecg_input dut (
        .clk(clk), .rst_n(rst_n), .start(start),
        .sample_in(sample_in), .sample_valid(sample_valid),
        .ecg_data_out(ecg_data_out), .data_valid(data_valid),
        .ready_out(ready_out), .sample_count(sample_count), .window_done(window_done)
    );

    always #5 clk = ~clk;

    initial begin
        $dumpfile("simulation/waveforms/tb_ecg_input.vcd");
        $dumpvars(0, tb_ecg_input);
        $readmemh("simulation/input_vectors/ecg_normal_256.hex", mem);
        #12 rst_n = 1; start = 1;
        for (i = 0; i < 256; i = i + 1) begin
            @(negedge clk);
            sample_in = mem[i];
            sample_valid = 1;
            @(posedge clk);
            #1;
            if (!data_valid || ecg_data_out !== mem[i])
                mismatches = mismatches + 1;
        end
        @(negedge clk) sample_valid = 0;
        #20;
        if (mismatches == 0) $display("PASS: tb_ecg_input (256 samples, 0 mismatches)");
        else                 $display("FAIL: tb_ecg_input (%0d mismatches)", mismatches);
        $finish;
    end
endmodule
