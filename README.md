# PPDB SmartSchool

## Masalah yang diselesaikan
Setiap tahun pada masa Penerimaan Peserta Didik Baru (PPDB), calon peserta didik dan orang tua sering mengalami kesulitan dalam memilih sekolah lanjutan (SMA, SMK, atau MA) yang sesuai dengan target akademik dan tingkat persaingannya. Data peringkat serta nilai UTBK LTMPT masih tersebar dalam ribuan baris data mentah dari tahun ke tahun sehingga sulit dibaca, dibandingkan, dan dipetakan secara objektif.

**PPDB SmartSchool** hadir sebagai aplikasi web sistem cerdas untuk membantu mengelompokkan kategori daya saing sekolah (**Tinggi**, **Sedang**, dan **Rendah**), menyediakan fitur pencarian rekomendasi sekolah berdasarkan wilayah dan kategori, serta menampilkan visualisasi data interaktif yang dilengkapi penjelasan otomatis berbasis AI.

## Dataset
- **Sumber:** Kaggle — Top 1000 Sekolah UTBK LTMPT (https://www.kaggle.com/datasets/rezkyyayang/top-1000-sekolah-utbk-ltmpt)
- **Lisensi:** CC0: Public Domain
- **Jumlah data:** 2.993 baris data sekolah (995 data tahun 2020, 999 data tahun 2021, dan 999 data tahun 2022) yang mencakup jenjang SMA, SMK, dan MA di seluruh Indonesia.

## Metode
- **Algoritma Klasifikasi:** Random Forest Classifier (`scikit-learn`) dengan 3 fitur input (`Ranking`, `Tahun`, dan `Jenis` sekolah) untuk memprediksi 3 kelas kategori daya saing (**Tinggi**, **Sedang**, dan **Rendah**).
- **Integrasi AI:** Groq API untuk menghasilkan ringkasan dan analisis otomatis pada grafik di halaman Dashboard.
- **Framework Web:** Django (Python) dengan penyimpanan database SQLite untuk data sekolah dan riwayat prediksi.

## Hasil & evaluasi
- **Akurasi Uji Model:** `[Isi nilai akurasi dari notebook training, misal: 99.xx%]`
- **Contoh Uji Kasus Aplikasi:**

| No | Fitur yang Diuji | Input / Skenario | Hasil yang Diharapkan | Status |
|---|---|---|---|---|
| 1 | Klasifikasi Sekolah | Memilih Provinsi, Kab/Kota, Nama Sekolah, dan Tahun Data | Menampilkan kategori daya saing (Tinggi/Sedang/Rendah) dan tersimpan di Riwayat | Berhasil |
| 2 | Rekomendasi Sekolah | Filter berdasarkan Provinsi, Jenis (SMA/SMK/MA), Tahun, dan Kategori | Menampilkan daftar sekolah sesuai filter secara cepat (batch prediction) dengan pagination | Berhasil |
| 3 | Data Sekolah | Pencarian berdasarkan nama sekolah, NPSN, atau kota | Menampilkan data sekolah yang sesuai beserta nilai UTBK dan ranking | Berhasil |
| 4 | Penjelasan AI Grafik | Klik tombol "Penjelasan AI" pada grafik Dashboard | Menampilkan ringkasan, temuan utama, dan kesimpulan grafik secara rapi | Berhasil |

## Cara menjalankan
1. Pastikan Python dan Git sudah terpasang, lalu clone repository ini:
   ```bash
   git clone [https://github.com/dindaaulia0/PPDB_SmartSchool.git](https://github.com/dindaaulia0/PPDB_SmartSchool.git)
   cd PPDB_SmartSchool

## Refleksi singkat
- **Apa yang berhasil:** Aplikasi web PPDB SmartSchool berbasis Django berhasil dibangun dan diintegrasikan penuh dengan model *Random Forest Classifier*. Seluruh fitur utama—mulai dari Dashboard visualisasi data dengan penjelasan AI (Groq), pencarian Data Sekolah, Klasifikasi berjenjang berdasarkan lokasi, Rekomendasi sekolah menggunakan *batch prediction* yang cepat, hingga penyimpanan Riwayat Prediksi—berjalan dengan baik.
- **Keterbatasan:** Dataset hanya mencakup sekolah yang masuk daftar Top 1.000 UTBK LTMPT tahun 2020–2022, sehingga belum mencakup seluruh sekolah di Indonesia. Selain itu, hasil klasifikasi hanya bersifat referensi daya saing historis dan bukan penentu atau jaminan kelulusan PPDB.
- **Rencana perbaikan:** Menambahkan data sekolah terbaru jika tersedia, menyediakan fitur perbandingan langsung antar dua sekolah, serta menambahkan filter zonasi atau jarak lokasi agar rekomendasi semakin relevan untuk kebutuhan PPDB.