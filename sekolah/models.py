from django.db import models

# Mengatur struktur tabel database.
class DataSekolah(models.Model):
    JENIS_SEKOLAH = [
        ("SMA", "SMA"),
        ("SMK", "SMK"),
        ("MA", "MA"),
    ]

    npsn = models.CharField(max_length=20)
    nama_sekolah = models.CharField(max_length=255)
    ranking = models.IntegerField(null=True, blank=True)
    nilai_utbk = models.FloatField()
    provinsi = models.CharField(max_length=100)
    kab_kota = models.CharField(max_length=100)
    jenis = models.CharField(max_length=10, choices=JENIS_SEKOLAH)
    tahun = models.IntegerField()

    class Meta:
        db_table = "data_sekolah"
        ordering = ["tahun", "ranking"]
        constraints = [
            models.UniqueConstraint(
                fields=["npsn", "tahun"],
                name="unik_sekolah_per_tahun"
            )
        ]

    def __str__(self):
        return f"{self.nama_sekolah} ({self.tahun})"


class RiwayatPrediksi(models.Model):
    JENIS_SEKOLAH = [
        ("SMA", "SMA"),
        ("SMK", "SMK"),
        ("MA", "MA"),
    ]

    KATEGORI = [
        ("Tinggi", "Tinggi"),
        ("Sedang", "Sedang"),
        ("Rendah", "Rendah"),
    ]

    # Identitas sekolah
    nama_sekolah = models.CharField(max_length=255, default="")
    npsn = models.CharField(max_length=20, default="")
    provinsi = models.CharField(max_length=100, default="")
    kab_kota = models.CharField(max_length=100, default="")

    # Data hasil klasifikasi
    nilai_utbk = models.FloatField()
    tahun = models.IntegerField()
    jenis = models.CharField(max_length=10, choices=JENIS_SEKOLAH)
    kategori = models.CharField(max_length=10, choices=KATEGORI)
    tanggal_prediksi = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "riwayat_prediksi"
        ordering = ["-tanggal_prediksi"]

    def __str__(self):
        return f"{self.nama_sekolah or 'Nama belum tersimpan'} - {self.kategori}"

    class Meta:
        db_table = "riwayat_prediksi"
        ordering = ["-tanggal_prediksi"]

    def __str__(self):
        return f"{self.nama_sekolah or 'Sekolah lama'} - {self.kategori}"
