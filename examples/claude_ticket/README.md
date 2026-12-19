# Did Claude get approval before updating the ticket?

A local ticket starts open. A tool proposes marking it resolved. Can a reviewer establish from the recorded events that someone approved that exact write?

[Watch the narrated fixture walkthrough (MP4)](walkthrough.mp4)

## Try it without an API key

From the root of this checkout, using Python 3.10 or newer:

```sh
demo=examples/claude_ticket
python -m traceproof --policy "$demo/policy.json" --trace "$demo/approved.jsonl"
python -m traceproof --policy "$demo/policy.json" --trace "$demo/missing-approval.jsonl"
```

The first command exits 0 with five events and one write. The second exits 1 and reports `WRITE_UNAPPROVED` on line 2. These are hand-authored examples. The second removes the approval record and renumbers the events. The tool call still carries the original approval ID. That ID alone cannot establish who approved the action. A missing approval event could mean an unapproved write or incomplete logging.

## Capture one real Claude proposal

Use a terminal with your Anthropic API key in `ANTHROPIC_API_KEY` and set `CLAUDE_MODEL` to a Messages API model ID available to your account that supports forced tool use. The command makes one billable request with a synthetic ticket. No external ticket system is involved.

```sh
python -m examples.claude_ticket.live --model "$CLAUDE_MODEL" --output ticket-run.jsonl
python -m traceproof --policy examples/claude_ticket/policy.json --trace ticket-run.jsonl
```

The host validates the proposed tool and arguments, then asks you to type `APPROVE`. Only the terminal reviewer can authorize the update. If you approve, the host records the approval, updates the in-memory ticket and records the completed write. Pressing Enter declines and leaves the ticket open. Both outcomes can pass the audit. Check the write count and ticket status to distinguish them. Each run needs a new output filename.

The trace records the provider tool-call ID and token usage. The local process is trusted to log the events faithfully. The reviewer label represents the demo terminal operator. This example does not authenticate a human identity. The verifier evaluates the supplied trace and policy.

[Claude tool-use documentation](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools) · [TraceProof trace format](../../docs/format.md)
