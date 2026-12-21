# FLOW-CONTRACT — Potong Sel LJK APK

## CROP-01: potong + tandai sel dari foto lembar
- Aktor: guru/user pemegang HP, sedang mengumpulkan data latih.
- Entry: buka APK, pilih jenis kertas, tekan "Muat foto".
- Alur 3 langkah:
  1. **Foto** — pilih mode `LJK 35` atau `Latih F4`; muat satu/banyak foto; putar bila perlu. LJK minta klik 4 sudut tabel; Latih F4 mendeteksi kertas otomatis (tanpa 4 titik) lalu langsung ke langkah 2.
  2. **Grid** — geser slider Atas/Bawah/Kiri/Kanan + baris per blok sampai garis pas. Slider lanjutan (jarak blok, kolom No, putar, miring, 15 slider per blok, tarik baris, contak sheet) ada di belakang tombol "Atur manual" yang default tertutup.
  3. **Tandai** — pilih jenis di panel brush, lalu **ketuk sel** untuk menandai satu sel, atau nyalakan **Tempel** lalu geser untuk menandai banyak sel sekaligus. Jenis: `kosong`, `garis`, `x`, `bulat-tutup`, `bulat-keliling`, `lain`. Tersedia **Urungkan** (satu batch per ketukan/goresan) dan **Kosongkan semua**.
- Sukses: ZIP di `Downloads/LJKCrop/` berisi crop per jenis ke folder masing-masing (`garis/q01_A.png`, `x/q02_B.png`, …), `table_rectified.png`, dan `meta.json` berisi `cells: [{q, opt, type, file}]`, `counts`, `types`, `row_counts`. 175 sel → 177 file; 750 sel (F4) → 752 file.
- Gagal + pulih: foto gagal dibuka → pesan + pilih foto lain; titik kurang dari 4 (LJK) → tombol Atur grid disable; grid meleset → slider dasar, atau "Atur manual", atau Ulangi titik; export gagal → pesan error, tombol bisa ditekan lagi; ZIP bridge gagal → pesan jelas, tidak fallback diam-diam.
- Back/exit: back dari webview kembali ke keadaan sebelumnya bila ada; kalau tidak, keluar aplikasi. Titik, grid, blok, baris, **jenis tiap sel**, mode, dan langkah disimpan otomatis ke localStorage per identitas foto (nama+ukuran+lastModified) dan dipulihkan saat foto dibuka lagi. Putar/Reset/Ulangi titik minta konfirmasi.
- Data: file foto tidak di-upload. Hanya ZIP hasil export yang ditulis ke Downloads. Semua pemrosesan lokal di WebView.
- Non-goal: tidak membaca/menilai jawaban, tidak mengirim data ke server, tidak mengubah foto asli.

## State matrix
- Muat foto: empty state → loading bitmap → canvas dengan 4 titik (LJK) / langsung grid (F4).
- Titik: 0..3 = Atur grid disable; 4 = aktif; titik bisa digeser.
- Grid: sebelum proses = panel grid disembunyikan; sesudah proses = slider dasar + "Atur manual".
- Tandai: brush aktif selalu ada satu; hitungan per jenis tampil langsung; ukuran array sel = baris × 5, ikut berubah saat jumlah baris/mode berubah.
- Export: idle → menyiapkan (baris × 5) + 2 file → sukses tersimpan / error bisa retry.

## Platform floor
- minSdk 26. File picker memakai ACTION_OPEN_DOCUMENT (persistable URI). MediaStore.Downloads dipakai di API 29+, fallback getExternalFilesDir di API 26-28. WebView memakai asset lokal, tanpa INTERNET permission.
