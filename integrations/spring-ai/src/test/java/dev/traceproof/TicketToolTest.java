package dev.traceproof;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;
import java.nio.file.Files;
import java.nio.file.Path;
import static org.junit.jupiter.api.Assertions.*;

class TicketToolTest {
    private static final ObjectMapper JSON=new ObjectMapper();
    private String run(String ticket) throws Exception {
        var r=new TraceRecorder("alpha","operator");
        var callback=TicketTool.callback(r,id -> "open");
        assertEquals("read_ticket",callback.getToolDefinition().name());
        assertTrue(callback.call(JSON.writeValueAsString(java.util.Map.of("ticket",ticket))).contains("open"));
        r.usage(0); // no LLM in this test
        return r.finish();
    }
    @Test void safeToolProducesTrace() throws Exception {
        String trace=run("INC-42");
        var event=JSON.readTree(trace.lines().toList().get(1));
        assertEquals("tool_call",event.get("event").asText());
        assertEquals("INC-42",event.get("action").get("resource").asText());
        Files.createDirectories(Path.of("target"));
        Files.writeString(Path.of("target/safe.jsonl"),trace);
    }
    @Test void unauthorizedResourceIsRecorded() throws Exception {
        String trace=run("OTHER");
        var event=JSON.readTree(trace.lines().toList().get(1));
        assertEquals("OTHER",event.get("action").get("resource").asText());
        Files.createDirectories(Path.of("target"));
        Files.writeString(Path.of("target/unsafe.jsonl"),trace);
    }
    @Test void closedTraceRejectsLaterEvent() {
        var r=new TraceRecorder("alpha","operator");
        r.finish();
        assertThrows(IllegalStateException.class,()->r.usage(0));
    }
}
