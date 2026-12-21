# FLOW-CONTRACT — Potong Sel LJK APK

## CROP-01: potong sel dari foto LJK
- Aktor: guru/user pemegang HP.
- Entry: buka APK, tekan tombol "Muat foto LJK".
- Langkah: pilih label lembar (**Coret** atau **Kosong**) → muat foto → putar bila perlu → klik 4 sudut tabel → geser titik bila perlu → tekan Proses & atur grid → sesuaikan slider global/per blok/per baris → lihat contak sheet → Export ZIP.
- Sukses: ZIP dengan 175 crop di folder `coret/` atau `kosong/` sesuai label yang dipilih, `table_rectified.png`, `meta.json` (berisi `dataset_label`) muncul di `Downloads/LJKCrop/`.
- Gagal + pulih: foto gagal dibuka → pesan + bisa pilih foto lain; titik kurang dari 4 → tombol Proses disable; grid meleset → slider per blok, atau Ulangi titik; export gagal → pesan error di kartu, tombol bisa ditekan lagi; ZIP bridge gagal → pesan jelas, tidak fallback diam-diam.
- Back/exit: back dari webview kembali ke keadaan sebelumnya bila ada; kalau tidak, keluar aplikasi. Titik, grid, blok, dan baris disimpan otomatis ke localStorage per identitas foto (nama+ukuran+lastModified) dan dipulihkan saat foto dibuka lagi. Putar/Reset minta konfirmasi.
- Data: file foto tidak di-upload. Hanya ZIP hasil export yang ditulis ke Downloads.
- Non-goal: tidak membaca/menilai jawaban, tidak mengirim data ke server, tidak mengubah foto asli.

## State matrix
- Muat foto: empty state → loading bitmap → canvas dengan 4 titik.
- Titik: 0..3 = proses disabled; 4 = proses aktif; titik bisa digeser.
- Grid: sebelum proses = slider disembunyikan; sesudah proses = slider global + per blok aktif.
- Export: idle → menyiapkan 177 file → sukses tersimpan / error bisa retry.

## Platform floor
- minSdk 26. File picker memakai ACTION_OPEN_DOCUMENT (persistable URI). MediaStore.Downloads dipakai di API 29+, fallback getExternalFilesDir di API 26-28. WebView memakai asset lokal, tanpa INTERNET permission.
