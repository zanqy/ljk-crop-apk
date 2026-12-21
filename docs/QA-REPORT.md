# QA — Potong Sel LJK 1.7

Perubahan 1.7: dropdown mode di toolbar, **LJK 35** dan **Latih F4**. Memilih mode mengatur ulang `50/50/50` atau `15/15/5`, mereset offset blok/baris, menyimpan setingan per foto. Ini mencegah setingan lembar latih mengubah grid LJK biasa menjadi gepeng.

Perubahan 1.6: tombol **Pakai contoh** tidak lagi pakai `fetch('demo.jpg')` yang diblokir WebView `file://` di vivo; sekarang pakai `<img>` + canvas. Sudah diverifikasi langsung di vivo 1808: versi 1.5 dulu layar hitam karena `webview_provider` nyasar ke `com.android.chrome` yang tidak terpasang; provider diarahkan ke `com.google.android.webview`, lalu aplikasi render normal, demo terbuka, preset **Latih F4** mengubah grid jadi 50/50/50 dan nomor blok 1/51/101.

Perubahan 1.5: jumlah baris per blok bisa dipilih. Preset LJK 35 = 15/15/5; preset Latih F4 = 50/50/50 (150 baris, 750 sel). Bisa juga diketik manual 1–60 baris per blok.

Perubahan 1.4: tombol label **Coret/Kosong** per foto. ZIP hasil export menaruh crop di folder `coret/` atau `kosong/`, dan `meta.json` menyimpan `dataset_label`. PDF lembar latih grid penuh F4 150 baris/750 sel dibuat di `sekolah&OSIS/dokumen/ujian/`.

Perubahan 1.3: setingan tiap foto (titik, grid, blok, baris) disimpan otomatis di localStorage dan dipulihkan saat foto dibuka lagi. Reset titik/baris dan putar foto minta konfirmasi. Export yang gagal sekarang memunculkan pesan jelas dan bisa diulang, bukan diam-diam fallback ke download WebView.

Perubahan 1.2: mode **Tarik baris** (tiap nomor 1–35 punya offset X/Y sendiri), grid per sel digambar ulang supaya penyesuaian baris terlihat jelas, dan `meta.json` ikut menyimpan `rows`.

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
- Package `com.scannerlembar.ljkcrop`, versionCode 8, versionName 1.7.
- APK 2.485.321 byte, SHA-256 `f9a8838a52e2334a602897dec4d4f9feedc8c422eaec2750fbe795f5bf517758`.
- `aapt dump badging`: launchable `MainActivity`, label `Potong Sel LJK`.
- `apksigner verify`: debug keystore, SHA-256 cert `8eaa...75ad`.
- `unzip -p apk assets/index.html | grep -c "Panel ini bisa di-scroll sendiri"` = 1.
- Tes browser: setelah zoom 125%, `canvasWrap.scrollWidth 1034 > clientWidth 827`, `.side.scrollHeight 975 > clientHeight 495`, `body overflow hidden`; export masih 177 file.
- Tes drag baris: pointer event sintetis menggeser baris 1 menjadi `{x:70,y:35}`, baris 2 dan 10 tetap `{x:0,y:0}`; `meta.json` berisi `"rows"`.
- Tes auto-save: setelah proses, localStorage menyimpan 4 titik + grid + 35 baris; reload halaman, buka foto yang sama, grid otomatis dipulihkan (`processed:true`, gridTop 6.4).
- Tes export bridge sukses: `AndroidZip.saveZip` menerima base64 1.057.296 karakter dan status `Tersimpan: Downloads/LJKCrop/... (177 file)`.
- Tes export bridge gagal: `saveZip` mengembalikan `""`, status memunculkan pesan gagal, tombol bisa dipakai lagi.
- Tes label: pilih Kosong → file pertama `kosong/q01_A.png` dan `meta.dataset_label='kosong'`; pilih Coret → `coret/q01_A.png` dan `meta.dataset_label='coret'`.
- Tes preset F4: `rowCounts=[50,50,50]`, `rows.length=150`, export 752 file: `coret/q01_A.png` sampai `coret/q150_E.png`, `meta.questions.length=150`, ZIP ~1,74 MB.
- Tes dropdown mode: pilih `f4` → rowCounts `[50,50,50]`, 150 baris; pilih `ljk` → `[15,15,5]`, 35 baris; setingan blok/baris direset. Dropdown terlihat di toolbar vivo 1.7.
- PDF F4 150 baris/750 sel lolos cek visual: huruf jelas, tidak tumpang tindih, masih bisa dicoret tangan.

## Bukti rilis
- Release: https://github.com/zanqy/preview/releases/tag/v-ljkcrop-1.7
- Asset: https://github.com/zanqy/preview/releases/download/v-ljkcrop-1.7/PotongSelLJK-1.7.apk
- Asset HTTP 200, content-length 2.485.321 byte.

## Yang belum
- File picker, JS bridge `AndroidZip.saveZip`, dan alur export sudah diverifikasi di browser dengan bridge simulasi, tetapi belum dijalankan dengan foto asli 140 lembar di HP.
- Foto nyata 140 lembar belum diproses lewat APK; alat web yang sama sudah diuji dengan contoh.

## Bukti perangkat
- HP Infinix X6833B serial `102752537I003495` terhubung via USB saat 1.3 dipasang.
- `adb install -r PotongSelLJK-1.3.apk` sukses; `dumpsys package` menunjukkan `versionCode=4`, `versionName=1.3`.
- Aplikasi 1.3 diluncurkan lewat monkey launcher; `mCurrentFocus` = `com.scannerlembar.ljkcrop/.MainActivity`.
- Logcat 150 baris terakhir tidak menunjukkan `FATAL EXCEPTION`/`AndroidRuntime`.
- Screenshot layar awal menampilkan empty state, tombol Muat foto/Pakai contoh, dan tiga indikator langkah tanpa error.
- 1.4 belum dipasang karena HP tidak tersambung saat build selesai.
- 1.5/1.6 dipasang ke vivo 1808 lewat `pm install -r` (adb install biasa timeout karena Play Protect). `dumpsys` versi 1.6 = versionCode 7.
- WebView provider vivo diubah dari `com.android.chrome` (tidak terpasang) ke `com.google.android.webview`.
- Di vivo 1.6: aplikasi render normal, tombol Pakai contoh berhasil, 4 titik + Proses berhasil, panel 'Baris per blok' terbaca 15/15/5, tombol Latih F4 ditap → 50/50/50 dan nomor blok 1/51/101.
