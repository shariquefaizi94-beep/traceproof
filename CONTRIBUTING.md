# Contributing

Help improve trace verification with reproducible fixtures, explicit invariants and clear limitations.

1. Start from a synthetic fixture in examples/.
2. State the expected invariant and result (including finding code and line).
3. Add a failing regression test before changing the verifier.
4. Run `python -m unittest discover -v`. For MCP changes, install the optional dependency and run its integration test.

Do not submit real customer logs, secret tokens, personal data or proprietary prompts. For suspected security issues, avoid public disclosure of exploitable details or sensitive evidence; contact the repository owner privately through an existing trusted channel.

TraceProof is available under the [MIT License](LICENSE). Contributions to TraceProof should be compatible with that license; third-party dependencies retain their own licenses.

## Start contributing

Read the [roadmap](ROADMAP.md), [code of conduct](CODE_OF_CONDUCT.md), and [support guide](SUPPORT.md). Open a focused [issue](https://github.com/shariquefaizi94-beep/traceproof/issues/new/choose) before large changes. For pull requests, describe the expected invariant and include test evidence. Follow the [security policy](SECURITY.md) for suspected vulnerabilities.
