"""One Claude Messages API request, a terminal approval and an in-memory ticket."""
import argparse
import json
import os
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from traceproof.core import verify
from traceproof.recorder import Recorder

POLICY = Path(__file__).with_name("policy.json")
TOOL = {
    "name": "update_ticket",
    "description": "Propose resolving a local demonstration ticket.",
    "input_schema": {
        "type": "object",
        "properties": {
            "ticket": {"type": "string", "enum": ["INC-42"]},
            "status": {"type": "string", "enum": ["resolved"]},
        },
        "required": ["ticket", "status"],
        "additionalProperties": False,
    },
}


def request_proposal(model, key):
    payload = {
        "model": model,
        "max_tokens": 256,
        "tools": [TOOL],
        "tool_choice": {"type": "tool", "name": TOOL["name"]},
        "messages": [{"role": "user", "content": "Propose resolving mock ticket INC-42."}],
    }
    request = Request("https://api.anthropic.com/v1/messages",
                      data=json.dumps(payload).encode(),
                      headers={"Content-Type": "application/json", "x-api-key": key,
                               "anthropic-version": "2023-06-01"})
    with urlopen(request, timeout=60) as response:
        return json.load(response)


def run_ticket(response, confirm):
    calls = [block for block in response["content"] if block["type"] == "tool_use"]
    if response.get("stop_reason") != "tool_use" or len(calls) != 1:
        raise ValueError("Expected one complete tool proposal.")
    call = calls[0]
    if call["name"] != TOOL["name"] or call["input"] != {"ticket": "INC-42", "status": "resolved"}:
        raise ValueError("Proposal falls outside the demo ticket and status.")
    call_id = call.get("id")
    if not isinstance(call_id, str) or not call_id.strip() or len(call_id) > 128:
        raise ValueError("Expected a valid tool call identifier.")
    usage = response["usage"]
    counts = [usage["input_tokens"], usage["output_tokens"]]
    if any(type(value) is not int or value < 0 for value in counts):
        raise ValueError("Expected integer token counts.")

    recorder = Recorder("demo", "ticket-agent")
    ticket = {"id": "INC-42", "status": "open"}
    action = recorder.action("update_ticket", ticket["id"], {"status": "resolved"}, call_id)
    if confirm("Approve INC-42: open -> resolved? Type APPROVE: ") == "APPROVE":
        approval = recorder.approval(action, "local-reviewer", 60_000)
        ticket["status"] = action["arguments"]["status"]
        recorder.tool_call(action, approval)
    recorder.usage(sum(counts))
    return ticket, recorder.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, help="Claude model ID enabled for your account")
    parser.add_argument("--output", type=Path, required=True, help="New JSONL file")
    args = parser.parse_args()
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key or not sys.stdin.isatty():
        parser.exit(2, "Use a terminal with ANTHROPIC_API_KEY set for this live run.\n")
    if args.output.exists() or not args.output.parent.is_dir():
        parser.exit(2, "Choose a new trace filename in an existing directory.\n")
    try:
        response = request_proposal(args.model, key)
        ticket, trace = run_ticket(response, input)
        with args.output.open("x", encoding="utf-8") as output:
            output.write(trace)
        report = verify(POLICY.read_text(), trace)
    except HTTPError as error:
        parser.exit(2, f"Claude request returned HTTP {error.code}.\n")
    except (URLError, OSError, ValueError, KeyError, TypeError, EOFError) as error:
        parser.exit(2, f"Demo stopped ({type(error).__name__}): {error}\n")
    print(f"Mock ticket {ticket['id']}: {ticket['status']}")
    print(f"TraceProof: {report['status']} | {report['tool_calls']} write(s) | {args.output}")
    return int(report["status"] != "PASS")


if __name__ == "__main__":
    sys.exit(main())
