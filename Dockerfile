# Dockerfile for building Tunnel Tools Android APK
# Usage: docker build -t tunnel-tools . && docker run --rm -v ${PWD}/bin:/app/bin tunnel-tools

FROM ubuntu:22.04

# Avoid interactive prompts during package installation
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    python3-venv \
    python3-dev \
    build-essential \
    git \
    zip \
    unzip \
    openjdk-17-jdk-headless \
    libssl-dev \
    libffi-dev \
    libsqlite3-dev \
    zlib1g-dev \
    libncurses5-dev \
    libbz2-dev \
    libreadline-dev \
    libgdbm-dev \
    libdb-dev \
    libexpat1-dev \
    liblzma-dev \
    libncursesw5-dev \
    tk-dev \
    uuid-dev \
    wget \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Set Java environment
ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PATH=$JAVA_HOME/bin:$PATH

# Install buildozer
RUN pip3 install --no-cache-dir --break-system-packages buildozer cython

# Create working directory
WORKDIR /app

# Copy project files
COPY . .

# Accept Android SDK licenses in advance
RUN mkdir -p $HOME/.android && echo "count=0" > $HOME/.android/repositories.cfg

# Pre-download Android SDK/NDK to speed up builds
RUN buildozer android debug 2>&1 | head -100 || true

# Default command builds the APK
CMD ["buildozer", "-v", "android", "debug"]