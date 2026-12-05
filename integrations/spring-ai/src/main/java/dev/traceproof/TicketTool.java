package dev.traceproof;

import org.springframework.ai.tool.ToolCallback;
import org.springframework.ai.tool.function.FunctionToolCallback;
import java.util.Map;
import java.util.function.Function;

/** Actual Spring AI callback for a synthetic, side-effect-free ticket read. */
public final class TicketTool {
    public record TicketRequest(String ticket) {}
    private TicketTool() { }

    public static ToolCallback callback(TraceRecorder recorder, Function<String,String> read) {
        Function<TicketRequest,String> tracedRead = request -> {
            recorder.toolCall("read_ticket",request.ticket(),Map.of("ticket",request.ticket()));
            return read.apply(request.ticket());
        };
        return FunctionToolCallback.builder("read_ticket",tracedRead)
            .description("Read a synthetic IT ticket by identifier")
            .inputType(TicketRequest.class)
            .build();
    }
}
