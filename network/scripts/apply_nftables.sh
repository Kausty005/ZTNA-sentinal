#!/usr/bin/env bash
# Apply ZTNA Sentinel nftables micro-segmentation policy safely.
set -euo pipefail

CONF_FILE="${1:-/app/network/firewall/nftables.conf}"

if ! command -v nft >/dev/null 2>&1; then
  echo "[ZTNA-NFT] ERROR: 'nft' binary not found. Install nftables package." >&2
  exit 1
fi

if [[ ! -f "$CONF_FILE" ]]; then
  echo "[ZTNA-NFT] ERROR: Configuration file not found: $CONF_FILE" >&2
  exit 1
fi

echo "[ZTNA-NFT] Syntax-checking $CONF_FILE ..."
nft -c -f "$CONF_FILE"

echo "[ZTNA-NFT] Applying atomic ruleset to Linux kernel ..."
nft -f "$CONF_FILE"

echo "[ZTNA-NFT] Active inet ztna_filter ruleset:"
nft list table inet ztna_filter
