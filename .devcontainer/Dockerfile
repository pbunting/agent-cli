FROM ubuntu:latest

RUN apt-get update && apt-get upgrade -y && \
    apt-get install -y --no-install-recommends \
    ca-certificates \
    libatomic1 \
    curl \
    git \
    zstd \
    unzip \
    && update-ca-certificates --fresh \
    && rm -rf /var/lib/apt/lists/*

# Install application dependencies
# # UV
RUN mkdir /uv
ADD https://astral.sh/uv/install.sh /uv/uv-install.sh
RUN chmod +x /uv/uv-install.sh && \
    /uv/uv-install.sh && \
    rm /uv/uv-install.sh
ENV PATH="/root/.local/bin:${PATH}"

# # Python
RUN /root/.local/bin/uv python install 3.15