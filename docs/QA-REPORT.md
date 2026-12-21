# QA — Potong Sel LJK 1.1

Perubahan 1.1: panel grid bisa di-scroll sendiri (body overflow hidden, `.side` overflow-y auto), grid bisa di-zoom lewat tombol −/+ atau pinch dua jari, dan overlay grid lebih tebal/kontras dengan isi sel berwarna.

## Alur diuji
- Muat foto contoh dari asset lokal (WebView).
- Tandai 4 sudut tabel lewat `setPoints`, proses warp ke kanonik 1440×1110.
- Atur grid global: top/gap/no/rotasi/shear.
- Atur grid per blok: 15 slider (X, Y, Lebar, Putar, Miring untuk 3 blok).
- Contak sheet 175 crop tampil.
- `buildExportFiles()` menghasilkan 177 file: 175 crop, `table_rectified.png`, `meta.json`.
- `zipStore()` menghasilkan ZIP valid, sekitar 760–790 KB.

## Bukti build
- `JAVA_HOME=~/jdk21 ANDROID_HOME=~/Android/Sdk ./gradlew :app:assembleDebug` sukses.
- Package `com.scannerlembar.ljkcrop`, versionCode 2, versionName 1.1.
- APK 2.481.293 byte, SHA-256 `43e202ad5198daf6dea48572cbd1c9255d05e2acdf983e54e1bf69eee2cd9e9f`.
- `aapt dump badging`: launchable `MainActivity`, label `Potong Sel LJK`.
- `apksigner verify`: debug keystore, SHA-256 cert `8eaa...75ad`.
- `unzip -p apk assets/index.html | grep -c "Panel ini bisa di-scroll sendiri"` = 1.
- Tes browser: setelah zoom 125%, `canvasWrap.scrollWidth 1034 > clientWidth 827`, `.side.scrollHeight 975 > clientHeight 495`, `body overflow hidden`; export masih 177 file.

## Bukti rilis
- Release: https://github.com/zanqy/preview/releases/tag/v-ljkcrop-1.1
- Asset: https://github.com/zanqy/preview/releases/download/v-ljkcrop-1.1/PotongSelLJK-1.1.apk
- Asset HTTP 200, content-length 2.481.293 byte.

## Yang belum
- HP Infinix X6833B tidak tersambung saat build selesai (yang terbaca hanya vivo 1808), jadi alur file picker/JS bridge belum dijalankan di perangkat target.
- ZIP bridge `AndroidZip.saveZip` sudah diuji sebagai kode, tetapi belum diverifikasi hasilfile-nya di `Downloads/LJKCrop/` HP.
- Foto nyata 140 lembar belum diproses lewat APK; alat web yang sama sudah diuji dengan contoh.
