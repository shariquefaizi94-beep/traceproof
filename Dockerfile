FROM python:3.12-slim

LABEL org.opencontainers.image.title="TraceProof" \
      org.opencontainers.image.description="Local-first deterministic AI agent audit verification" \
      org.opencontainers.image.source="https://github.com/shariquefaizi94-beep/traceproof" \
      org.opencontainers.image.url="https://shariquefaizi94-beep.github.io/traceproof/" \
      org.opencontainers.image.documentation="https://github.com/shariquefaizi94-beep/traceproof/blob/main/docs/container.md" \
      org.opencontainers.image.licenses="MIT"

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY dist/*.whl /tmp/traceproof/
RUN python -m pip install --no-index --no-deps --no-cache-dir /tmp/traceproof/*.whl \
    && rm -rf /tmp/traceproof
COPY examples/policy.json examples/valid.jsonl examples/violations.jsonl /opt/traceproof/examples/
WORKDIR /work
USER 65532:65532
ENTRYPOINT ["traceproof"]
CMD ["--help"]
