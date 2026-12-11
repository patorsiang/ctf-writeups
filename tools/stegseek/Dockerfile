# stegseek has no Homebrew formula and its release .deb is amd64-only, so build it natively for arm64.
# Build: docker build -t ctf-stegseek tools/stegseek
# Run:   docker run --rm -v "$PWD":/work ctf-stegseek stegseek img.jpg /work/rockyou.txt
FROM ubuntu:24.04
ARG STEGSEEK_TAG=v0.6
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates git build-essential cmake libmhash-dev libmcrypt-dev libjpeg-dev zlib1g-dev \
    && git clone --depth 1 --branch "$STEGSEEK_TAG" https://github.com/RickdeJager/stegseek /src \
    && cmake -S /src -B /src/build && make -C /src/build -j"$(nproc)" install \
    && rm -rf /src /var/lib/apt/lists/*
WORKDIR /work
