#!/usr/bin/env bash
# Dynamically quarantine or release an IP address in Linux nftables.
# Usage: ./quarantine_ip.sh <add|remove> <ip_address> [timeout_e.g_15m]
set -euo pipefail

ACTION="${1:-}"
IP_ADDR="${2:-}"
TIMEOUT="${3:-15m}"

if [[ -z "$ACTION" || -z "$IP_ADDR" ]]; then
  echo "Usage: $0 <add|remove> <ip_address> [timeout]" >&2
  exit 1
fi

if ! command -v nft >/dev/null 2>&1; then
  echo "[ZTNA-NFT] nft binary not available" >&2
  exit 1
fi

if [[ "$ACTION" == "add" ]]; then
  nft add element inet ztna_filter quarantined_ips "{ $IP_ADDR timeout $TIMEOUT }"
  echo "[ZTNA-NFT] Quarantined $IP_ADDR for $TIMEOUT"
elif [[ "$ACTION" == "remove" ]]; then
  nft delete element inet ztna_filter quarantined_ips "{ $IP_ADDR }" || true
  echo "[ZTNA-NFT] Released $IP_ADDR from quarantine"
else
  echo "Unknown action: $ACTION (expected add or remove)" >&2
  exit 1
fi
