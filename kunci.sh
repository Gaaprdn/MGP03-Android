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
if [ -d engine/prdnxbe ]; then
    ev=$(tr -d ' \r\n' < engine/prdnxbe/ENGINE_VERSION 2>/dev/null || true)
    hv=$(sed -n 's/.*PRDNXBE_VERSION "\([^"]*\)".*/\1/p' engine/prdnxbe/common/engine_version.h 2>/dev/null | head -n 1 || true)
    av=$(sed -n 's/.*APP_VERSION_SUFFIX "\([^"]*\)".*/\1/p' engine/prdnxbe/common/version.h 2>/dev/null | head -n 1 || true)
    echo "Cek sebelum mengunci (ENGINE_VERSION=$ev, header=$hv, APP_VERSION_SUFFIX=$av):"
    if [ -n "$ev" ] && [ -n "$hv" ] && [ "$ev" != "$hv" ]; then
        echo "  PERINGATAN: ENGINE_VERSION ($ev) != PRDNXBE_VERSION ($hv)!" >&2
    fi
    echo "  [ ] Sudah baca engine/prdnxbe/PRDNXBE.md, SOP Recomp.md, Roadmap recomp.md"
    echo "  [ ] APP_VERSION_SUFFIX naik untuk build uji baru (common/version.h)"
    echo "  [ ] ENGINE_VERSION & engine_version.h naik jika kode engine berubah (+ PRDNXBE.md)"
    echo "  [ ] Catatan hasil uji & perubahan sudah ditulis di Roadmap recomp.md"
    echo "  [ ] Pengiriman dari AI: kirim .zip (tanpa password, kunci, .xbe, folder terbuka)"
fi
for d in engine/prdnxbe patch/patchprdn_*; do
    [ -d "$d" ] || continue
    tar -czf - -C "$(dirname "$d")" "$(basename "$d")" | openssl enc -aes-256-cbc -pbkdf2 -iter 200000 -md sha256 -salt -pass "file:$KEY" -out "$d.enc.baru"
    mv "$d.enc.baru" "$d.enc"
    echo "Tersimpan di $d.enc"
done
