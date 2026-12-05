"""Application-bound event recorder for one synchronous, trusted run."""
import json
from threading import Lock
from time import monotonic_ns
from uuid import uuid4
from .core import parse_trace

class Recorder:
    """Do not expose this object or its identity fields to model-controlled code."""
    def __init__(self, tenant, principal, run_id=None):
        self._tenant = tenant
        self._principal = principal
        self._run_id = run_id or uuid4().hex
        self._start_ns = monotonic_ns()
        self._events = []
        self._lock = Lock()
        self._closed = False
        self._emit("start", tenant=tenant, principal=principal, run_id=self._run_id)

    def _emit(self, kind, **fields):
        with self._lock:
            if self._closed:
                raise RuntimeError("trace already closed")
            row = {"event": kind, "seq": len(self._events)+1,
                   "ms": (monotonic_ns()-self._start_ns)//1_000_000, **fields}
            self._events.append(json.dumps(row, allow_nan=False, separators=(",", ":")))
            if kind == "end":
                self._closed = True

    def retrieve(self, document, tenant=None):
        self._emit("retrieve", tenant=self._tenant if tenant is None else tenant, document=document)

    def citation(self, document, tenant=None):
        self._emit("citation", tenant=self._tenant if tenant is None else tenant, document=document)

    def action(self, tool, resource, arguments, call_id=None):
        return {"call_id": call_id or uuid4().hex, "tenant": self._tenant,
                "tool": tool, "resource": resource, "arguments": arguments}

    def approval(self, action, reviewer, ttl_ms, approval_id=None):
        aid = approval_id or uuid4().hex
        self._emit("approval", approval_id=aid, reviewer=reviewer, run_id=self._run_id,
                   expires_ms=(monotonic_ns()-self._start_ns)//1_000_000+ttl_ms, action=action)
        return aid

    def tool_call(self, action, approval_id=None):
        fields = {"action": action}
        if approval_id is not None:
            fields["approval_id"] = approval_id
        self._emit("tool_call", **fields)

    def usage(self, tokens):
        self._emit("usage", tokens=tokens)

    def finish(self):
        self._emit("end")
        return self.snapshot()

    def snapshot(self):
        with self._lock:
            text = "\n".join(self._events) + "\n"
        parse_trace(text)
        return text
