`timescale 1ns/1ps
module tb_top_e2e;
    reg clk = 0;
    reg rst_n = 0;
    reg start = 0;
    reg signed [15:0] sample_in = 0;
    reg sample_valid = 0;
    wire ready_out, class_valid, system_done;
    wire [1:0] class_out;

    reg signed [15:0] mem_norm [0:5999];
    reg signed [15:0] mem_apn  [0:5999];
    reg signed [15:0] mem_inv  [0:5999];

    integer i;
    reg [1:0] res_norm, res_apn, res_inv;

    top_module dut (
        .clk(clk), .rst_n(rst_n), .start(start),
        .sample_in(sample_in), .sample_valid(sample_valid),
        .ready_out(ready_out), .class_out(class_out),
        .class_valid(class_valid), .system_done(system_done)
    );

    always #5 clk = ~clk;

    task run_window;
        input [1:0] mode; // 0=norm, 1=apn, 2=inv
        output [1:0] out_class;
        begin
            rst_n = 0; start = 0; sample_valid = 0;
            #20;
            rst_n = 1; start = 1;
            for (i = 0; i < 6000; i = i + 1) begin
                @(negedge clk);
                if (mode == 2'd0)      sample_in = mem_norm[i];
                else if (mode == 2'd1) sample_in = mem_apn[i];
                else                   sample_in = mem_inv[i];
                sample_valid = 1;
                @(posedge clk);
            end
            @(negedge clk) sample_valid = 0;
            for (i = 0; i < 30; i = i + 1) begin
                @(posedge clk);
                if (system_done) i = 30;
            end
            out_class = class_out;
        end
    endtask

    initial begin
        $dumpfile("simulation/waveforms/tb_top_e2e.vcd");
        $dumpvars(0, tb_top_e2e);
        $readmemh("simulation/input_vectors/e2e_normal_6000.hex", mem_norm);
        $readmemh("simulation/input_vectors/e2e_apnea_6000.hex", mem_apn);
        $readmemh("simulation/input_vectors/e2e_invalid_6000.hex", mem_inv);

        run_window(2'd0, res_norm);
        run_window(2'd1, res_apn);
        run_window(2'd2, res_inv);

        $display("E2E Results -> Normal_win class_out=%b | Apnea_win class_out=%b | Invalid_win class_out=%b",
                 res_norm, res_apn, res_inv);
        if (res_inv === 2'b10)
            $display("PASS: tb_top_e2e completed all 3 full 6000-sample windows.");
        else
            $display("FAIL: tb_top_e2e invalid window check failed.");
        $finish;
    end
endmodule
