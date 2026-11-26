FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml setup.py README.md ./
COPY ai_dept/ ./ai_dept/
COPY core/ ./core/
COPY 01-opportunity-discovery/ ./01-opportunity-discovery/
COPY 02-data-readiness/ ./02-data-readiness/
COPY 03-workflow-design/ ./03-workflow-design/
COPY 04-pilot-build-rollout/ ./04-pilot-build-rollout/
COPY 05-governance-risk/ ./05-governance-risk/
COPY 06-roi-board-reporting/ ./06-roi-board-reporting/
COPY workflows/ ./workflows/
COPY playbooks/ ./playbooks/
COPY sdk/ ./sdk/
COPY cli/ ./cli/
COPY bin/ ./bin/
COPY tests/ ./tests/

RUN pip install --no-cache-dir -e .

RUN chmod +x bin/ai-dept

ENTRYPOINT ["python3", "/app/bin/ai-dept"]
CMD ["--help"]
