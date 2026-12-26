`timescale 1ns/1ps
module control_unit (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       start,
    input  wire       window_done,
    input  wire       hrv_valid,
    input  wire       class_valid,
    output reg  [2:0] state,
    output reg        enable_pipeline,
    output reg        calc_hrv,
    output reg        classify_en,
    output reg        system_done
);
    localparam [2:0] IDLE               = 3'd0;
    localparam [2:0] INPUT_PROCESS      = 3'd1;
    localparam [2:0] FEATURE_EXTRACTION = 3'd2;
    localparam [2:0] CLASSIFICATION     = 3'd3;
    localparam [2:0] DONE               = 3'd4;

    always @(posedge clk) begin
        if (!rst_n) begin
            state           <= IDLE;
            enable_pipeline <= 1'b0;
            calc_hrv        <= 1'b0;
            classify_en     <= 1'b0;
            system_done     <= 1'b0;
        end else begin
            case (state)
                IDLE: begin
                    system_done <= 1'b0;
                    calc_hrv    <= 1'b0;
                    classify_en <= 1'b0;
                    if (start) begin
                        enable_pipeline <= 1'b1;
                        state           <= INPUT_PROCESS;
                    end else begin
                        enable_pipeline <= 1'b0;
                    end
                end

                INPUT_PROCESS: begin
                    enable_pipeline <= 1'b1;
                    if (window_done) begin
                        enable_pipeline <= 1'b0;
                        calc_hrv        <= 1'b1;
                        state           <= FEATURE_EXTRACTION;
                    end
                end

                FEATURE_EXTRACTION: begin
                    calc_hrv <= 1'b1;
                    if (hrv_valid) begin
                        calc_hrv    <= 1'b0;
                        classify_en <= 1'b1;
                        state       <= CLASSIFICATION;
                    end
                end

                CLASSIFICATION: begin
                    classify_en <= 1'b1;
                    if (class_valid) begin
                        classify_en <= 1'b0;
                        system_done <= 1'b1;
                        state       <= DONE;
                    end
                end

                DONE: begin
                    system_done <= 1'b1;
                    if (!start) begin
                        system_done <= 1'b0;
                        state       <= IDLE;
                    end
                end

                default: state <= IDLE;
            endcase
        end
    end
endmodule
