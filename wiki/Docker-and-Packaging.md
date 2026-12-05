<!-- traceproof-managed-wiki: source files live in wiki/ on main -->

# TraceProof container

The official GitHub Container Registry (GHCR) image packages the released TraceProof CLI. It is an alternative to the Python installation, not a replacement for PyPI.

## Install and run

The v0.2.0 image is built for Linux/amd64. The package must be publicly visible or you must have authorized GHCR access.

```bash
docker pull ghcr.io/shariquefaizi94-beep/traceproof:0.2.0
docker run --rm ghcr.io/shariquefaizi94-beep/traceproof:0.2.0 --help
```

Verify the bundled synthetic example with no network and a read-only container:

```bash
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
  ghcr.io/shariquefaizi94-beep/traceproof:0.2.0 \
  --policy /opt/traceproof/examples/policy.json \
  --trace /opt/traceproof/examples/valid.jsonl --format json
```

Change the trace path to `/opt/traceproof/examples/violations.jsonl` to see violations (exit code 1).

## Verify your own local files

Put a policy and JSONL trace in a directory named `evidence`. Files must be readable by the non-root container user (UID 65532).

```bash
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
  --mount type=bind,source="$(pwd)/evidence",target=/evidence,readonly \
  ghcr.io/shariquefaizi94-beep/traceproof:0.2.0 \
  --policy /evidence/policy.json --trace /evidence/trace.jsonl --format json
```

On an ARM host, specify `--platform linux/amd64` if your Docker environment supports emulation. The container includes the CLI and synthetic fixtures; optional MCP and framework dependencies are not installed. The container does not run or expose a web server. Exit code 0 means the supplied evidence passed, 1 means violations, and 2 means invalid input. Do not send private traces to a remote registry or put them into an image build context.

## How images are published

[Publish TraceProof container](https://github.com/shariquefaizi94-beep/traceproof/actions/workflows/traceproof-container.yml) downloads the published release wheel, matches its SHA-256 digest to the release checksum, builds a non-root image, checks all three exit codes without network access, publishes a version tag with the repository's temporary workflow token and verifies a registry pull. Only the wheel and synthetic fixtures from the release are included in the build context. The Python base image is refreshed at build time; use the reported image digest to pin a particular container build. Already published version tags are not intentionally overwritten. To publish a future version, run the workflow on main with its stable release tag.

[GitHub package page](https://github.com/users/shariquefaizi94-beep/packages?repo_name=traceproof) · [GitHub Releases](https://github.com/shariquefaizi94-beep/traceproof/releases) · [PyPI](https://pypi.org/project/traceproof-agent-audit/)

GHCR initially creates new packages with private visibility. For open-source distribution, the repository owner can change the linked package to Public in its package settings. GitHub's [package visibility documentation](https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility) explains that setting. Public GHCR images support unauthenticated pulls.

The original limitations of TraceProof apply: a passing report does not prove that logs are complete or authentic and is not runtime enforcement.

## Verified v0.2.0 release channels

- [GitHub Release](https://github.com/shariquefaizi94-beep/traceproof/releases/tag/v0.2.0): wheel, source distribution and SHA-256 checksums.
- [PyPI](https://pypi.org/project/traceproof-agent-audit/0.2.0/): public Python wheel, verified identical to the GitHub Release distribution.
- [Container publish run](https://github.com/shariquefaizi94-beep/traceproof/actions/runs/47493791257): checksum validation, three exit-code tests, successful image push and registry pull, and anonymous manifest access check.
- Image digest: `sha256:2d29499504f11406352c0d129aa5bb7540d7688478adbc13edd6a978596ad0bf`.

For future releases, [maintainer distribution guide](https://github.com/shariquefaizi94-beep/traceproof/blob/main/docs/release.md) describes GitHub Releases, PyPI Trusted Publishing and the static website.


---
[Back to Wiki home](./Home.md)
