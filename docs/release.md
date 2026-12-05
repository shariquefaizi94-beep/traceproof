# Distribution and hosting

Version 0.2.0 is [published on PyPI](https://pypi.org/project/traceproof-agent-audit/0.2.0/) and distributed via GitHub Releases. Install with `python -m pip install traceproof-agent-audit`. To reproduce a source build, use a trusted Python build environment:

```bash
python -m pip install build
python -m build
python -m pip install dist/traceproof_agent_audit-0.2.0-py3-none-any.whl
traceproof --help
traceproof-playground --help
```

Verify the contents of the archives, run unit tests and smoke-test the installed package. The local CLI has no third-party runtime dependencies; the MCP and LangGraph extras are optional.

To host the static landing page, publish the contents of website/ through a static hosting provider. For GitHub Pages, choose the GitHub Actions publishing source in the repository's Pages settings, then run or re-run the prepared Deploy TraceProof website workflow. The workflow uploads only website/, not the source tree or traces. The website workflow also deploys on main-branch website changes once Pages is enabled. It includes only recorded examples and does not accept or transmit audit traces. The live playground is a separate loopback-only Python server.

TraceProof is MIT licensed. The first public PyPI release was published successfully using GitHub Trusted Publishing. Before uploading artifacts to a registry, confirm distribution name availability, verify dependency constraints, review third-party notices and configure an authorized release identity. No registry credentials belong in source control.

## Publishing to PyPI (manual, token-free)

The [TraceProof package release workflow](https://github.com/shariquefaizi94-beep/traceproof/actions/workflows/traceproof-release.yml) builds the source and wheel distributions for validation, or retrieves the checksummed GitHub Release assets when publishing. It checks metadata using Twine, runs Python tests, verifies the installed CLI and retains artifacts. A push to the release configuration triggers validation only. A manual run defaults to validation only; the publication job is never eligible unless the explicit **publish** input is selected and the workflow runs from `main`.

The first release registered a [Trusted Publisher](https://docs.pypi.org/trusted-publishers/) in PyPI using the configuration below. For future releases, keep the publisher limited to this workflow:

| Field | Value (current repository) |
| --- | --- |
| PyPI project name | `traceproof-agent-audit` |
| GitHub owner | `shariquefaizi94-beep` |
| GitHub repository | `traceproof` |
| Workflow filename | `traceproof-release.yml` |
| Environment | `pypi` |

Configure the GitHub environment to restrict deployment to the default branch and use appropriate release approval controls where available. No permanent PyPI API token is needed.

For each future version, publish validated versioned GitHub Release assets and checksums first, then manually run the workflow with the exact new version from `pyproject.toml` and the publication input enabled. Do not re-upload an existing version. Verify the resulting project on PyPI and install in a clean environment.

First release: [successful publishing run](https://github.com/shariquefaizi94-beep/traceproof/actions/runs/47491519770).
