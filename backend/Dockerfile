FROM python:3.11-slim

WORKDIR /app

# Install Linux nftables firewall & network diagnostic utilities
RUN apt-get update && apt-get install -y --no-install-recommends \
    nftables \
    iproute2 \
    iputils-ping \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/app/ ./app/
COPY network/ ./network/

# Ensure Linux LF line endings and executable permissions for firewall scripts
RUN sed -i 's/\r$//' /app/network/scripts/*.sh && chmod +x /app/network/scripts/*.sh

EXPOSE 8000

ENTRYPOINT ["/app/network/scripts/entrypoint.sh"]
