#!/bin/sh
# Kunci lagi setelah mengedit. Pakai: sh kunci.sh /lokasi/prdnxbe.key  atau  sh kunci.sh (lalu ketik password)
# Hanya folder yang sedang terbuka yang ditulis ulang.
set -eu
repo=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
set -- "${1:-}" "$repo" "$tmp"
. "$repo/ambil_kunci.sh"
cd "$repo"
for d in engine/prdnxbe patch/patchprdn_*; do
    [ -d "$d" ] || continue
    tar -czf - -C "$(dirname "$d")" "$(basename "$d")" | openssl enc -aes-256-cbc -pbkdf2 -iter 200000 -md sha256 -salt -pass "file:$KEY" -out "$d.enc.baru"
    mv "$d.enc.baru" "$d.enc"
    echo "Tersimpan di $d.enc"
done
