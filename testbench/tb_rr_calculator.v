`timescale 1ns/1ps
module tb_rr_calculator;
    reg clk = 0;
    reg rst_n = 0;
    reg enable = 0;
    reg r_peak_pulse = 0;
    reg sample_tick = 0;
    wire [11:0] rr_interval_ms;
    wire rr_valid, invalid_rr_flag;

    integer i, mismatches = 0;

    rr_calculator dut (
        .clk(clk), .rst_n(rst_n), .enable(enable),
        .r_peak_pulse(r_peak_pulse), .sample_tick(sample_tick),
        .rr_interval_ms(rr_interval_ms), .rr_valid(rr_valid), .invalid_rr_flag(invalid_rr_flag)
    );

    always #5 clk = ~clk;

    initial begin
        $dumpfile("simulation/waveforms/tb_rr_calculator.vcd");
        $dumpvars(0, tb_rr_calculator);
        #12 rst_n = 1; enable = 1; sample_tick = 1;

        // First peak at sample 10, second at sample 90 (delta=80 -> 800 ms)
        for (i = 0; i < 100; i = i + 1) begin
            @(negedge clk);
            r_peak_pulse = (i == 10 || i == 90);
            @(posedge clk);
            #1;
            if (i == 90 && (!rr_valid || rr_interval_ms !== 12'd800))
                mismatches = mismatches + 1;
        end
        if (mismatches == 0) $display("PASS: tb_rr_calculator (800 ms verified, 0 mismatches)");
        else                 $display("FAIL: tb_rr_calculator (%0d mismatches)", mismatches);
        $finish;
    end
endmodule
