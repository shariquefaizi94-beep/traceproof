import json
import unittest
from pathlib import Path
from traceproof.core import verify
from traceproof.recorder import Recorder

ROOT = Path(__file__).resolve().parents[1]
POLICY = (ROOT/"examples/policy.json").read_text()

class RecorderTests(unittest.TestCase):
    def test_valid_read(self):
        r = Recorder("alpha","operator","r")
        r.retrieve("runbook-1")
        r.tool_call(r.action("read_ticket","INC-42",{}))
        r.citation("runbook-1")
        r.usage(0)
        self.assertEqual(verify(POLICY,r.finish())["status"],"PASS")
    def test_approved_write(self):
        r = Recorder("alpha","operator","r")
        a = r.action("update_ticket","INC-42",{"status":"resolved"})
        aid = r.approval(a,"supervisor",60000)
        r.tool_call(a,aid); r.usage(0)
        self.assertEqual(verify(POLICY,r.finish())["status"],"PASS")
    def test_snapshot_immutable(self):
        r = Recorder("alpha","operator","r")
        a = r.action("update_ticket","INC-42",{"status":"resolved"})
        aid = r.approval(a,"supervisor",60000)
        a["arguments"]["status"]="changed"
        r.tool_call(a,aid); r.usage(0)
        self.assertIn("WRITE_UNAPPROVED",{x["code"] for x in verify(POLICY,r.finish())["findings"]})
    def test_closure(self):
        r = Recorder("alpha","operator","r")
        r.usage(0); r.finish()
        with self.assertRaises(RuntimeError): r.usage(1)
    def test_contiguous_sequence(self):
        r=Recorder("alpha","operator","r")
        r.usage(0)
        events=[json.loads(line) for line in r.finish().splitlines()]
        self.assertEqual([e["seq"] for e in events],[1,2,3])
