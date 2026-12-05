package dev.traceproof;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/** One trusted synchronous request; persist traces externally in production. */
public final class TraceRecorder {
    private final String tenant;
    private final String runId = UUID.randomUUID().toString();
    private final long start = System.nanoTime();
    private final ObjectMapper mapper = new ObjectMapper();
    private final List<String> lines = new ArrayList<>();
    private boolean closed;

    public TraceRecorder(String tenant, String principal) {
        this.tenant = tenant;
        emit("start", Map.of("tenant", tenant, "principal", principal, "run_id", runId));
    }

    private synchronized void emit(String type, Map<String, ?> fields) {
        if (closed) throw new IllegalStateException("trace already closed");
        Map<String,Object> row = new LinkedHashMap<>();
        row.put("event",type); row.put("seq",lines.size()+1);
        row.put("ms",(System.nanoTime()-start)/1_000_000);
        row.putAll(fields);
        try { lines.add(mapper.writeValueAsString(row)); }
        catch (JsonProcessingException e) { throw new IllegalArgumentException("invalid audit event", e); }
        if ("end".equals(type)) closed=true;
    }

    public void toolCall(String tool, String resource, Map<String, ?> arguments) {
        emit("tool_call", Map.of("action", Map.of("call_id",UUID.randomUUID().toString(),
            "tenant",tenant,"tool",tool,"resource",resource,"arguments",arguments)));
    }
    public void usage(int tokens) { emit("usage",Map.of("tokens",tokens)); }
    public synchronized String finish() {
        emit("end",Map.of());
        return String.join("\n",lines)+"\n";
    }
}
