`timescale 1ns/1ps
module tb_qrs_detector;
    reg clk = 0;
    reg rst_n = 0;
    reg enable = 0;
    reg signed [15:0] filtered_ecg = 0;
    reg filter_valid = 0;
    wire r_peak_pulse, qrs_valid;

    reg signed [15:0] exp_mem [0:255];
    integer i, peak_cnt = 0;

    qrs_detector dut (
        .clk(clk), .rst_n(rst_n), .enable(enable),
        .filtered_ecg(filtered_ecg), .filter_valid(filter_valid),
        .r_peak_pulse(r_peak_pulse), .qrs_valid(qrs_valid)
    );

    always #5 clk = ~clk;

    initial begin
        $dumpfile("simulation/waveforms/tb_qrs_detector.vcd");
        $dumpvars(0, tb_qrs_detector);
        $readmemh("simulation/expected_outputs/fir_normal_256.hex", exp_mem);
        #12 rst_n = 1; enable = 1;
        for (i = 0; i < 256; i = i + 1) begin
            @(negedge clk);
            filtered_ecg = exp_mem[i];
            filter_valid = 1;
            @(posedge clk);
            #1;
            if (r_peak_pulse) peak_cnt = peak_cnt + 1;
        end
        #20;
        if (peak_cnt >= 1 && peak_cnt <= 6)
            $display("PASS: tb_qrs_detector (%0d R-peaks detected in 2.56s)", peak_cnt);
        else
            $display("FAIL: tb_qrs_detector (unexpected peak_cnt=%0d)", peak_cnt);
        $finish;
    end
endmodule
