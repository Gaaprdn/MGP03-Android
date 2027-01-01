# Wajib Dibaca Sebelum Mengubah Repo

Dokumen ini dibaca pertama oleh asisten AI sebelum menganalisis, mengedit, atau mengunci repo.

## 1. Setelah membuka kunci (`sh buka.sh`), wajib baca:
1. `engine/prdnxbe/PRDNXBE.md` — aturan tiga lapisan, aturan akses AI, dan catatan versi engine.
2. `engine/prdnxbe/SOP Recomp.md` — aturan build GitHub Actions, layar, format `.zip`, signing APK, dan log `.dev`.
3. `engine/prdnxbe/Roadmap recomp.md` — alur hemat token, checklist, dan catatan per build (`.devN`).

## 2. Jangan dilupakan setiap kali membuat perbaikan
- **Naikkan `APP_VERSION_SUFFIX`** di `engine/prdnxbe/common/version.h` (`.dev7` -> `.dev8`, dst.) untuk setiap build uji.
- **Naikkan `ENGINE_VERSION`** dan `engine/prdnxbe/common/engine_version.h` bersamaan **hanya** jika kode di `engine/prdnxbe/` berubah (angka kedua & ketiga maks 9, lalu carry).
- **Perbarui `Catatan versi`** di `engine/prdnxbe/PRDNXBE.md` jika `ENGINE_VERSION` naik.
- **Perbarui `Catatan game ini`** di `engine/prdnxbe/Roadmap recomp.md` (tulis hasil uji HP sebelumnya + rincian build `.devN` baru). Jangan centang item checklist sebelum diuji di HP.
- **Kunci ulang** dengan `sh kunci.sh` setelah selesai mengedit (kembalikan `.enc` yang tidak diubah agar diff tetap bersih).
- **Kemas sebagai `.zip`** dengan struktur sama persis dengan repo (sesuai `SOP Recomp.md` bagian 3).
  - Zip tidak boleh memuat password, file kunci (`prdnxbe.key`, `xbe.key`), `.xbe`, `.iso`, atau folder `engine/prdnxbe/` / `patch/patchprdn_*/` yang terbuka.
  - Jika mengubah `.github/workflows/*.yml`, berikan isi file `.yml` utuh di chat karena `ekstrak.yml` melewati folder `.github/`.
- **Jangan** menulis password asli ke berkas, log, atau commit.
- **Jujur** tentang apa yang belum dikompilasi atau belum diuji di HP.
