FROM python:3.11-slim AS builder

# Upgrade pip and silence root warning
RUN pip install --upgrade pip

# Allow pip to run as root without warnings
ENV PIP_BREAK_SYSTEM_PACKAGES=1

# Build dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc libffi-dev libssl-dev make && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Set PYTHONPATH so Python can find our modules
ENV PYTHONPATH=/app/src

# Copy dependencies list
COPY requirements.txt ./

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the app
COPY . .

# Ensure scripts are executable
RUN chmod +x scripts/*.sh

# Default command
CMD ["/bin/sh", "-c", "make -n"]
