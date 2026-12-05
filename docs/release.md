# Distribution and hosting

Version 0.2.0 is a local package installed from this source tree. Build a wheel and source archive with a trusted Python build environment:

```bash
python -m pip install build
python -m build
python -m pip install dist/traceproof_agent_audit-0.2.0-py3-none-any.whl
traceproof --help
traceproof-playground --help
```

Verify the contents of the archives, run unit tests and smoke-test the installed package. The local CLI has no third-party runtime dependencies; the MCP and LangGraph extras are optional.

To host the static landing page, publish the contents of website/ through a static hosting provider. For GitHub Pages, choose the GitHub Actions publishing source in the repository's Pages settings, then run or re-run the prepared Deploy TraceProof website workflow. The workflow uploads only website/, not the source tree or traces. The website workflow also deploys on main-branch website changes once Pages is enabled. It includes only recorded examples and does not accept or transmit audit traces. The live playground is a separate loopback-only Python server.

TraceProof is MIT licensed. Public package distribution has not occurred. Before uploading artifacts to a registry, confirm distribution name availability, verify dependency constraints, review third-party notices and configure an authorized release identity. No registry credentials belong in source control.

## Publishing to PyPI (manual, token-free)

The [TraceProof package release workflow](https://github.com/shariquefaizi94-beep/traceproof/actions/workflows/traceproof-release.yml) builds the source and wheel distributions, checks their metadata using Twine, runs the Python tests, verifies the installed CLI and retains the artifacts. A push to the release configuration triggers validation only. A manual run defaults to validation only; the publication job is never eligible unless the explicit **publish** input is selected and the workflow runs from `main`.

Once the package name and publisher account are confirmed, configure a [pending Trusted Publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) in PyPI. This is an account-level operation. Authorize only the release workflow:

| Field | Value (current repository) |
| --- | --- |
| PyPI project name | `traceproof-agent-audit` |
| GitHub owner | `shariquefaizi94-beep` |
| GitHub repository | `traceproof` |
| Workflow filename | `traceproof-release.yml` |
| Environment | `pypi` |

Configure the GitHub environment to restrict deployment to the default branch and use appropriate release approval controls where available. No permanent PyPI API token is needed.

After verifying the distribution name is available, reviews and tests pass, and the publisher is configured, manually run the workflow with the exact version from `pyproject.toml` and the publication input enabled. Verify the resulting project on PyPI and install in a clean environment. Do not advertise `pip install traceproof-agent-audit` until the package is actually published.
