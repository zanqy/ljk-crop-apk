# QA — Potong Sel LJK 1.0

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
- Package `com.scannerlembar.ljkcrop`, versionCode 1, versionName 1.0.
- APK 2.480.549 byte, SHA-256 `d9584326f300a1fa05f9925ef56a1172e4ab5ef230f9b702c8a32fc789f09bac`.
- `aapt dump badging`: launchable `MainActivity`, label `Potong Sel LJK`.
- `apksigner verify`: debug keystore, SHA-256 cert `8eaa...75ad`.
- `unzip -p apk assets/index.html | grep -c AndroidZip.saveZip` = 2 (bridge + fallback).

## Bukti rilis
- Release: https://github.com/zanqy/preview/releases/tag/v-ljkcrop-1.0
- Asset: https://github.com/zanqy/preview/releases/download/v-ljkcrop-1.0/PotongSelLJK-1.0.apk
- Asset HTTP 200, content-length 2.480.549 byte.

## Yang belum
- HP Infinix X6833B tidak tersambung saat build selesai (yang terbaca hanya vivo 1808), jadi alur file picker/JS bridge belum dijalankan di perangkat target.
- ZIP bridge `AndroidZip.saveZip` sudah diuji sebagai kode, tetapi belum diverifikasi hasilfile-nya di `Downloads/LJKCrop/` HP.
- Foto nyata 140 lembar belum diproses lewat APK; alat web yang sama sudah diuji dengan contoh.
