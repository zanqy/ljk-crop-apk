# QA — Potong Sel LJK 1.10

Dua keluhan user: tombol Contak sheet susah diakses, dan crop ikut mengambil huruf baris lain.

**1. Contak sheet dipindah ke toolbar**, tepat di samping kontrol zoom (`− 100% +`). Tombol muncul di langkah 2 dan 3 (saat `rectCanvas` sudah ada), disembunyikan di langkah 1. Dihapus dari dalam panel "Atur manual".

**2. Crop dikunci ke ukuran sel.** Akar masalahnya: `cropCellCanvas` selalu memotong kotak tetap 64×64 di tengah sel, tanpa peduli tinggi baris.

| | tinggi baris | crop lama | bocor |
|---|---|---|---|
| LJK | 70,7 px | 64 px | 0 (muat) |
| F4 | **39,5 px** | 64 px | **24,5 px** |

Itu sebabnya contak sheet F4 penuh potongan huruf baris tetangga. Sekarang sumber crop = kotak sel itu sendiri dikali 0,96 (jaring pengaman kalau grid meleset tipis), jadi tidak pernah melewati baris:

- F4: 59,2 × 37,9 px (dulu 64 × 64)
- LJK: 70,7 × 67,9 px

Keluaran tetap 64×64, tapi rasio asli dipertahankan (`drawCellInto` pakai fit + center, sisanya putih). Akibatnya huruf F4 (sel pendek) dan LJK (sel hampir persegi) sama-sama proporsional — kalau dipaksa jadi kotak penuh, huruf F4 jadi gepeng 1,56×.

## Verifikasi (lembar F4 asli, bukan foto LJK)
- Geometri: `rowH` 39,5 px, `src.h` 37,9 px → selisih −1,6 px, artinya tidak mungkin ikut mengambil baris tetangga.
- Contak sheet dibuka lewat tombol toolbar: 1228×3652, 750 sel. Cek visual → **tidak ada** potongan huruf baris lain di tepi atas/bawah; huruf utuh dan terpusat.
- Pixel 4 crop ekspor (`q01_A`, `q01_B`, `q02_A`, `q50_E`, `q120_D`): `dark` 30–55 px, `min` 39–75 (ada huruf), `mean` ~251 (latar putih) → isi benar, bukan kosong.
- Export tetap 752 file, `meta.cells` 750.
- Catatan pengujian: menyalakan grid F4 di atas foto LJK bikin sebagian sel jatuh di kertas kosong → crop putih. Itu artefak tes, bukan bug; ulangan dengan lembar F4 asli berisi huruf normal.
- Catatan: `buildExportFiles` (750× `toBlob`) melebihi batas evaluasi 5 detik harness kalau tab di-background; setelah `Page.bringToFront` jalan normal.

## Rombak UX 1.9 (3 langkah + label per sel)

**Alur baru: 3 langkah** — `1 Foto` → `2 Grid` → `3 Tandai`. Indikator di bawah kanvas, tombol aksi ikut langkah (`Atur grid →`, `Tandai sel →`, `Simpan ZIP`).

**Label pindah dari per foto ke PER SEL.** Sebelumnya satu foto masuk folder `coret/` ATAU `kosong/`, sehingga 450 sel kosong ikut masuk `coret/` kalau cuma 300 yang dicoret. Sekarang tiap sel punya jenis sendiri:

- 6 jenis: `kosong`, `garis`, `x`, `bulat-tutup`, `bulat-keliling`, `lain`
- Ketuk sel = tandai satu; tombol **Tempel** = geser menempel untuk banyak sel sekaligus (satu kali urungkan per goresan)
- **Urungkan** dan **Kosongkan semua**
- Panel brush menampilkan jumlah tiap jenis secara langsung (`Tercoret 5 · kosong 170 · dari 175 sel`)
- Sel di kanvas diwarnai sesuai jenis (fill .45 + border .95); sel kosong netral

**Export per jenis.** `buildExportFiles` menaruh crop di folder jenisnya + `meta.json` berisi `cells: [{q, opt, type, file}]`, `counts`, `types`, `row_counts`. Total 175 sel = 177 file (175 crop + `table_rectified.png` + `meta.json`); F4 = 752 file.

**Dibuang:** kartu "Cara pakai" panjang (jadi tips ringkas yang bisa ditutup), tombol label per foto `Coret/Kosong`, 3 baris status menumpuk (`saveStatus`/`labelStatus`), 3 paragraf catatan, tombol "Muat foto" dobel, pill 3 langkah lama.

**Disembunyikan di "Atur manual"** (default tertutup): 4 slider lanjutan (jarak blok, kolom No, putar, miring) + 15 slider per blok + Reset baris + Contak sheet. Slider dasar yang tetap terlihat: Atas/Bawah/Kiri/Kanan + Baris per blok.

**Bug yang ketemu dan diperbaiki saat rombak:**
- Array `cells` tidak ikut diubah saat ganti mode → F4 masih punya 175 sel (harusnya 750). Ditambah `syncCells()`; ganti mode me-reset label, ubah jumlah baris mempertahankan label lama sejauh muat.
- Patch sempat salah mengubah `current.state.rowCounts = next` jadi `= rc` (rc belum di-clamp) → dikembalikan.
- Patch sempat menghapus entri `['x','Geser X',...]` di `BLOCK_SPECS` → dikembalikan.

## Verifikasi (browser, viewport HP 390×844)
- 6 brush selebar seragam 114×54, `grid-auto-rows:1fr`, tidak ada overflow horizontal.
- Ketukan asli (PointerEvent sintetis) menandai 1 sel: `5 → 6` tercoret, urungkan balik ke `5`.
- Kosongkan semua = 1 entri urungkan (batch), 1 undo membalikkan 5 sekaligus.
- Export LJK: 177 file, folder `garis/` 1, `kosong/` 170, `x/` 1, `bulat-tutup/` 1, `bulat-keliling/` 1, `lain/` 1, root 2; `meta.cells` 175.
- Export F4: 752 file, `meta.cells` 750, `counts` cocok.
- Alur F4: pilih Latih F4 → auto-detect → kanvas 1440×2211 → 750 sel.
- Catatan pengujian: `toBlob` terukur 1003ms saat tab di-background (throttle timer 1 detik); setelah `Page.bringToFront` jadi 2ms. Bukan bug aplikasi.

## Perubahan 1.8 (anti-gepeng + F4 tanpa 4 titik)

- **Kanvas per-mode.** Semula semua foto dipaksa ke kanvas tetap 1440×1110 (lanskap). Rasio itu cocok untuk tabel LJK (±180×139 mm) tapi bukan lembar F4 (±180×299 mm), sehingga kertas F4 dipepet jadi gepeng dan baris menumpuk. Sekarang LJK tetap 1440×1110, F4 jadi **1440×2211** (potret, rasio 215:330).
- **Mode F4 tanpa 4 titik.** `autoQuad()` deteksi tepi kertas dari area terang (sudut ekstrem TL/TR/BR/BL), otomatis isi titik, langsung masuk langkah atur grid. Fallback: bingkai foto margin 2%. Mode LJK tetap manual 4 titik.
- **Default grid F4 dihitung dari generator PDF** (`tools/make_training_sheet_f4.py`), bukan nebak: top 6.31% (di bawah header 11 pt), bottom 4.30%, kiri/kanan 8.14% (margin 17.5 mm), gap 4.17%, No 16.36%. Nilai `bottom` sempat salah 5.17% lalu diperbaiki.
- **appMode tersimpan terpisah** (`ljkcrop.mode`): pilih Latih F4 sekali, foto baru berikutnya ikut F4. Ganti mode mereset grid/blok/baris ke default mode itu.
- Teks status export tidak lagi hardcode "175 crop" tapi ikut jumlah baris.

## Verifikasi alignment F4 (angka, bukan klaim)
Render PDF F4 ke PNG → masukkan ke alat → mode F4 auto-detect → bandingkan posisi garis overlay vs cetak asli (`tools/check_f4_align.py`):
- Tepi blok vertikal: **mean 0,51 px, max 1,22 px** (6 garis, dua arah).
- Rasio sel overlay **1,559** vs cetak 9,2×5,9 mm = **1,559** (persis, bukti tidak gepeng).
- Pusat huruf A–E kolom A terhadap pusat sel: mean ~3 px, max ~6 px (≤0,15 baris) → huruf tidak terpotong.
- Cek visual: kertas tegak/proporsional, tidak ada baris tumpang-tindih, huruf seluruhnya di dalam sel.
- Catatan: lembar cetak F4 hanya punya tepi blok + header, tidak ada garis pemisah baris, jadi verifikasi horizontal memakai posisi huruf.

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
- Package `com.scannerlembar.ljkcrop`, versionCode 11, versionName 1.10.
- APK 2.489.909 byte, SHA-256 `623bd37e424d40689b4e850acb7b50360759f8f138cfab9b5c0b46cd47ba6306`.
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
- Release: https://github.com/zanqy/preview/releases/tag/v-ljkcrop-1.10
- Asset: https://github.com/zanqy/preview/releases/download/v-ljkcrop-1.10/PotongSelLJK-1.10.apk
- Asset HTTP 200, content-length 2.489.909 byte.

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
- 1.8 dipasang ke vivo 1808 (versionCode 9), dibuka ulang tanpa `FATAL EXCEPTION`. Infinix tidak tersambung saat build, jadi 1.8 belum terpasang di Infinix.
- 1.9 dipasang ke vivo 1808 (versionCode 10), dibuka tanpa `FATAL EXCEPTION`, screenshot menampilkan UI 3 langkah baru dan tombol Coret/Kosong lama sudah hilang. Infinix tetap tidak tersambung.
- 1.9 juga dipasang ke Infinix X6833B (versionCode 10) saat tersambung USB, dibuka tanpa `FATAL EXCEPTION`.
- 1.10 dipasang ke vivo 1808 (versionCode 11), dibuka tanpa `FATAL EXCEPTION`. Infinix putus lagi saat build 1.10.
