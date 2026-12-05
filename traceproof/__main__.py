import argparse
import json
import sys
from pathlib import Path
from .core import InputError, MAX_BYTES, verify

def _read(path):
    with Path(path).open("rb") as handle:
        data = handle.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise InputError("file exceeds size limit")
    return data.decode("utf-8")

def main(argv=None):
    parser = argparse.ArgumentParser(prog="traceproof", description="Verify an AI-agent JSONL trace against a policy")
    parser.add_argument("--policy", required=True)
    parser.add_argument("--trace", required=True)
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    try:
        report = verify(_read(args.policy), _read(args.trace))
    except (InputError, OSError, UnicodeError) as exc:
        # Do not reveal filenames or raw trace data on read errors.
        message = str(exc) if isinstance(exc, InputError) else "cannot read UTF-8 input"
        print(json.dumps({"status": "INVALID", "error": message}) if args.format == "json" else f"INVALID: {message}")
        return 2
    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print(f'{report["status"]}: {report["events"]} events | {report["tool_calls"]} calls | {report["tokens"]} tokens')
        for finding in report["findings"]:
            print(f'  line {finding["line"]:>3}  {finding["code"]}: {finding["detail"]}')
        print(f'{len(report["findings"])} findings — {report["scope"]}')
    return int(report["status"] != "PASS")

if __name__ == "__main__":
    sys.exit(main())
