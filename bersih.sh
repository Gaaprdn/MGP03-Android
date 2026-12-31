#!/bin/sh
# Hapus folder lama dan salinan yang tidak terkunci. Pakai: sh bersih.sh /lokasi/prdnxbe.key
set -eu
KEY=$(realpath "${1:-prdnxbe.key}")
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
# jangan hapus apa pun kalau arsip tidak bisa dibuka
for f in engine/prdnxbe.enc patch/patchprdn_*.enc; do
    openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -md sha256 -pass "file:$KEY" -in "$f" -out "$tmp/a.tgz" 2>/dev/null && mkdir -p "$tmp/$(dirname "$f")" && tar -xzf "$tmp/a.tgz" -C "$tmp/$(dirname "$f")" 2>/dev/null || { echo "Kunci salah atau $f rusak, tidak ada yang dihapus" >&2; exit 1; }
done
rm -rf native src/game src/d3d src/sound src/audio src/common ENGINE_VERSION PRDNXBE.md
rmdir src 2>/dev/null || true
for d in engine/prdnxbe patch/patchprdn_*; do
    [ -d "$d" ] || continue
    if diff -r "$d" "$tmp/$d" >/dev/null 2>&1; then rm -rf "$d"; echo "Dihapus: $d"
    else echo "Dibiarkan: $d berbeda dari arsip, jalankan kunci.sh dulu"; fi
done
echo "Selesai"
