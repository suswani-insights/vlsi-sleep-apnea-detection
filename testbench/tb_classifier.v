`timescale 1ns/1ps
module tb_classifier;
    reg clk = 0;
    reg rst_n = 0;
    reg classify_en = 0;
    reg [11:0] mean_rr = 0, sdnn_val = 0, rmssd_val = 0;
    reg hrv_valid = 0, invalid_signal_flag = 0;
    wire [1:0] class_out;
    wire class_valid;

    // 22 vectors: [43:32]=mean_rr, [31:20]=sdnn, [19:8]=rmssd, [7:4]=invalid, [3:0]=expected
    reg [43:0] vecs [0:21];
    integer i, mismatches = 0;

    apnea_classifier dut (
        .clk(clk), .rst_n(rst_n), .classify_en(classify_en),
        .mean_rr(mean_rr), .sdnn_val(sdnn_val), .rmssd_val(rmssd_val),
        .hrv_valid(hrv_valid), .invalid_signal_flag(invalid_signal_flag),
        .class_out(class_out), .class_valid(class_valid)
    );

    always #5 clk = ~clk;

    initial begin
        $dumpfile("simulation/waveforms/tb_classifier.vcd");
        $dumpvars(0, tb_classifier);
        $readmemh("simulation/input_vectors/classifier_vectors.hex", vecs);
        #12 rst_n = 1; classify_en = 1;

        for (i = 0; i < 22; i = i + 1) begin
            @(negedge clk);
            mean_rr             = vecs[i][43:32];
            sdnn_val            = vecs[i][31:20];
            rmssd_val           = vecs[i][19:8];
            invalid_signal_flag = vecs[i][4];
            hrv_valid           = 1;
            @(posedge clk);
            #1;
            if (!class_valid || class_out !== vecs[i][1:0])
                mismatches = mismatches + 1;
        end
        if (mismatches == 0) $display("PASS: tb_classifier (22/22 vectors matched, 0 mismatches)");
        else                 $display("FAIL: tb_classifier (%0d mismatches)", mismatches);
        $finish;
    end
endmodule
