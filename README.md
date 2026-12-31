# Xbox Recomp (PrdnXBE)

Alat untuk rekompilasi game Xbox orisinal ke Android (arm64) dan Linux. Tidak memuat file game.

## Struktur
- `core/` alat umum: `sdk/` (recompiler dan runtime) dan `tools/`
- `engine/` engine PrdnXBE (terkunci), lisensinya (`LICENSE.md`), lisensi SDK `core/sdk/` (`LICENSE-SDK.txt`), dan `THIRD_PARTY.txt`
- `patch/` penyesuaian per game (terkunci) dan `game_hooks.toml`
- `app/` proyek Android

## Pakai untuk satu game
1. Siapkan `default.xbe` dari disc milik sendiri. Versi XDK-nya harus ada di `core/sdk/xdk/` (sekarang hanya 5849).
2. Enkripsi: `openssl enc -aes-256-cbc -pbkdf2 -iter 200000 -md sha256 -salt -pass file:xbe.key -in default.xbe -out default.xbe.enc`
3. Isi `port.env`: `NAMA`, `REPO_PRIVATE`, dan `XBE_SHA1` (boleh kosong).
4. Secret: `PRDNXBE_KEY_B64`, `XBE_KEY`, `PRIVATE_TOKEN`.
5. Actions, jalankan `build`. APK dan log masuk ke Releases repo private.

## Engine dan patch
Minta `prdnxbe.key` atau password kepada pemilik, jalankan `sh buka.sh`, lalu patuhi `PRDNXBE.md`, `SOP Recomp.md`, dan `Roadmap recomp.md` di `engine/prdnxbe/`. Setelah mengedit, kunci lagi dengan `sh kunci.sh`.

APK memuat kode game hasil rekompilasi: jangan disebarkan.
