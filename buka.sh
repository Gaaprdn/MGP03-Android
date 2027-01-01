#!/bin/sh
# Buka engine dan patch. Pakai: sh buka.sh /lokasi/prdnxbe.key  atau  sh buka.sh (lalu ketik password)
set -eu
repo=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
set -- "${1:-}" "$repo" "$tmp"
. "$repo/ambil_kunci.sh"
cd "$repo"
# semua berkas harus bisa dibuka sebelum ada yang ditulis
for f in engine/prdnxbe.enc patch/patchprdn_*.enc; do
    n=$(basename "$f" .enc); d=$(dirname "$f")
    openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -md sha256 -pass "file:$KEY" -in "$f" -out "$tmp/$n.tgz" 2>/dev/null && tar -tzf "$tmp/$n.tgz" >/dev/null 2>&1 || { echo "Kunci salah atau $f rusak" >&2; exit 1; }
done
for f in engine/prdnxbe.enc patch/patchprdn_*.enc; do tar -xzf "$tmp/$(basename "$f" .enc).tgz" -C "$(dirname "$f")"; done
echo "Terbuka: engine/prdnxbe/ dan patch/patchprdn_*/"
echo ""
echo "WAJIB BACA sebelum mengedit:"
echo "  1. AGENTS.md"
echo "  2. engine/prdnxbe/PRDNXBE.md"
echo "  3. engine/prdnxbe/SOP Recomp.md"
echo "  4. engine/prdnxbe/Roadmap recomp.md"
