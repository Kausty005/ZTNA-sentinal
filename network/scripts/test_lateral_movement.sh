#!/usr/bin/env bash
# Automated Lateral Movement & Micro-Segmentation Verification Script (Linux / Docker)
set -euo pipefail

CONTROLLER_URL="${CONTROLLER_URL:-http://localhost:8090}"

echo "======================================================================"
echo " ZTNA Sentinel - Lateral Movement & Micro-Segmentation Verification"
echo "======================================================================"

if command -v nft >/dev/null 2>&1; then
  echo "[1/3] Verifying nftables configuration syntax..."
  nft -c -f /app/network/firewall/nftables.conf && echo "  -> PASS: nftables.conf syntax valid"
  if nft list table inet ztna_filter >/dev/null 2>&1; then
    echo "  -> PASS: inet ztna_filter table loaded in kernel"
  else
    echo "  -> INFO: inet ztna_filter not loaded (container may lack NET_ADMIN)"
  fi
else
  echo "[1/3] nft binary not present in current shell; testing via Controller API"
fi

echo "[2/3] Running automated lateral movement matrix via Controller PEP..."
curl -sS -X POST "${CONTROLLER_URL}/api/network/test-lateral-movement" | python3 -m json.tool

echo "[3/3] Fetching live traffic logs (permitted + blocked)..."
curl -sS "${CONTROLLER_URL}/api/network/flows?limit=15" | python3 -m json.tool | head -n 45

echo "======================================================================"
echo " Lateral Movement Verification Complete"
echo "======================================================================"
