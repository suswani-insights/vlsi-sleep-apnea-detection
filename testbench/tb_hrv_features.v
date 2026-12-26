`timescale 1ns/1ps
module tb_hrv_features;
    reg clk = 0;
    reg rst_n = 0;
    reg calc_en = 0;
    reg [11:0] rr_interval_ms = 0;
    reg rr_valid = 0;
    reg window_done = 0;
    wire [11:0] mean_rr, sdnn_val, rmssd_val;
    wire hrv_valid, invalid_signal_flag;

    integer i, mismatches = 0;

    hrv_features dut (
        .clk(clk), .rst_n(rst_n), .calc_en(calc_en),
        .rr_interval_ms(rr_interval_ms), .rr_valid(rr_valid), .window_done(window_done),
        .mean_rr(mean_rr), .sdnn_val(sdnn_val), .rmssd_val(rmssd_val),
        .hrv_valid(hrv_valid), .invalid_signal_flag(invalid_signal_flag)
    );

    always #5 clk = ~clk;

    initial begin
        $dumpfile("simulation/waveforms/tb_hrv_features.vcd");
        $dumpvars(0, tb_hrv_features);
        #12 rst_n = 1; calc_en = 1;

        // Feed 6 identical 800 ms RR intervals -> mean=800, sdnn=0, rmssd=0
        for (i = 0; i < 6; i = i + 1) begin
            @(negedge clk);
            rr_interval_ms = 12'd800;
            rr_valid = 1;
            @(posedge clk);
        end
        @(negedge clk);
        rr_valid = 0;
        window_done = 1;
        @(posedge clk);
        #1;
        if (!hrv_valid || invalid_signal_flag || mean_rr !== 12'd800 || sdnn_val !== 12'd0 || rmssd_val !== 12'd0)
            mismatches = mismatches + 1;

        if (mismatches == 0) $display("PASS: tb_hrv_features (0 mismatches)");
        else                 $display("FAIL: tb_hrv_features (%0d mismatches)", mismatches);
        $finish;
    end
endmodule
