from django.contrib import admin
from .models import DataSekolah, RiwayatPrediksi


@admin.register(DataSekolah)
class DataSekolahAdmin(admin.ModelAdmin):
    list_display = (
        "npsn",
        "nama_sekolah",
        "jenis",
        "nilai_utbk",
        "provinsi",
        "tahun",
    )

    list_filter = ("jenis", "provinsi", "tahun")

    search_fields = ("npsn", "nama_sekolah")


@admin.register(RiwayatPrediksi)
class RiwayatPrediksiAdmin(admin.ModelAdmin):
    list_display = (
        "nilai_utbk",
        "tahun",
        "jenis",
        "kategori",
        "tanggal_prediksi",
    )

    list_filter = ("kategori", "jenis", "tahun")
