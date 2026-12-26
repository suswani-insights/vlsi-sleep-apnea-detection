`timescale 1ns/1ps
module tb_top_smoke;
    reg clk = 0;
    reg rst_n = 0;
    reg start = 0;
    reg signed [15:0] sample_in = 0;
    reg sample_valid = 0;
    wire ready_out, class_valid, system_done;
    wire [1:0] class_out;

    integer i;

    top_module dut (
        .clk(clk), .rst_n(rst_n), .start(start),
        .sample_in(sample_in), .sample_valid(sample_valid),
        .ready_out(ready_out), .class_out(class_out),
        .class_valid(class_valid), .system_done(system_done)
    );

    always #5 clk = ~clk;

    initial begin
        $dumpfile("simulation/waveforms/tb_top_smoke.vcd");
        $dumpvars(0, tb_top_smoke);
        #12 rst_n = 1; start = 1;

        // Feed 6000 flatline (0) samples -> should trigger Invalid Signal (2'b10)
        for (i = 0; i < 6000; i = i + 1) begin
            @(negedge clk);
            sample_in = 16'sd0;
            sample_valid = 1;
            @(posedge clk);
        end
        @(negedge clk) sample_valid = 0;

        // Wait for system_done
        for (i = 0; i < 20; i = i + 1) begin
            @(posedge clk);
            if (system_done) i = 20;
        end

        if (system_done && class_out === 2'b10)
            $display("PASS: tb_top_smoke (6000 samples, system_done=1, class_out=10 Invalid Signal)");
        else
            $display("FAIL: tb_top_smoke (system_done=%b, class_out=%b)", system_done, class_out);
        $finish;
    end
endmodule
