# Sandbox image for Naughty List: the tools the agent's skill runs, nothing else.
FROM nvcr.io/nvidia/base/ubuntu:24.04
RUN apt-get update \
 && apt-get install -y --no-install-recommends curl ca-certificates python3 jq \
 && rm -rf /var/lib/apt/lists/* \
 && groupadd --system sandbox \
 && useradd --system --gid sandbox --home-dir /sandbox --create-home --shell /bin/bash sandbox
WORKDIR /sandbox
