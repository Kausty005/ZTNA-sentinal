#!/usr/bin/env bash
# Container Entrypoint for ZTNA Controller + Linux nftables Enforcement
set -euo pipefail

CONF_FILE="/app/network/firewall/nftables.conf"

if command -v nft >/dev/null 2>&1 && [[ -f "$CONF_FILE" ]]; then
  if nft -c -f "$CONF_FILE" >/dev/null 2>&1; then
    if nft -f "$CONF_FILE" >/dev/null 2>&1; then
      echo "[ZTNA-ENTRYPOINT] Linux nftables inet ztna_filter enforced in kernel!"
    else
      echo "[ZTNA-ENTRYPOINT] Kernel netfilter restricted (no NET_ADMIN); running nftables ruleset compiler + SDN PEP mode."
    fi
  else
    echo "[ZTNA-ENTRYPOINT] Warning: nftables syntax check returned non-zero."
  fi
else
  echo "[ZTNA-ENTRYPOINT] Running SDN PEP mode."
fi

exec uvicorn app.main:app --host 0.0.0.0 --port 8000
