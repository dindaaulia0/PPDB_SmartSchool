import json
import os
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd
from groq import Groq

from django.conf import settings
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from .models import DataSekolah, RiwayatPrediksi

# Mengatur proses dan logika setiap halaman.
# ==========================================
# MEMUAT MODEL MACHINE LEARNING
# ==========================================

@lru_cache(maxsize=1)
def load_model():
    folder_model = Path(settings.BASE_DIR) / "machine_learning"

    model = joblib.load(folder_model / "model_klasifikasi.joblib")
    metadata = joblib.load(folder_model / "metadata_model.joblib")

    return model, metadata


# ==========================================
# FUNGSI PREDIKSI KATEGORI
# ==========================================

def prediksi_kategori(sekolah):
    model, metadata = load_model()

    data_input = pd.DataFrame([{
        "Ranking": sekolah.ranking,
        "Tahun": sekolah.tahun,
        "Jenis": sekolah.jenis,
    }])

    hasil = model.predict(data_input)[0]

    return str(hasil)


# ==========================================
# DASHBOARD
# ==========================================

def dashboard(request):
    total_sekolah = DataSekolah.objects.values("npsn").distinct().count()

    total_sma = (
        DataSekolah.objects.filter(jenis="SMA")
        .values("npsn")
        .distinct()
        .count()
    )

    total_smk = (
        DataSekolah.objects.filter(jenis="SMK")
        .values("npsn")
        .distinct()
        .count()
    )

    total_ma = (
        DataSekolah.objects.filter(jenis="MA")
        .values("npsn")
        .distinct()
        .count()
    )

    total_provinsi = DataSekolah.objects.values("provinsi").distinct().count()

    rata_rata = DataSekolah.objects.aggregate(rata=Avg("nilai_utbk"))["rata"] or 0

    sekolah_teratas = DataSekolah.objects.filter(tahun=2022).order_by("ranking")[:5]

    # GRAFIK 1: JUMLAH DATA SEKOLAH PER TAHUN
    data_tahun = list(
        DataSekolah.objects.values("tahun")
        .annotate(total=Count("id"))
        .order_by("tahun")
    )

    # GRAFIK 2: JUMLAH SEKOLAH BERDASARKAN JENIS
    data_jenis = []
    for jenis_sekolah in ["SMA", "SMK", "MA"]:
        jumlah = (
            DataSekolah.objects.filter(jenis=jenis_sekolah)
            .values("npsn")
            .distinct()
            .count()
        )
        data_jenis.append({
            "jenis": jenis_sekolah,
            "total": jumlah,
        })

    # GRAFIK 3: SEPULUH SEKOLAH DENGAN NILAI UTBK TERTINGGI
    data_top = list(
        DataSekolah.objects.filter(tahun=2022)
        .order_by("-nilai_utbk")
        .values("nama_sekolah", "nilai_utbk")[:10]
    )

    # GRAFIK 4: DISTRIBUSI KATEGORI DARI RIWAYAT PREDIKSI
    jumlah_kategori = {
        "Tinggi": 0,
        "Sedang": 0,
        "Rendah": 0,
    }

    hasil_kategori = (
        RiwayatPrediksi.objects.values("kategori")
        .annotate(total=Count("id"))
    )

    for item in hasil_kategori:
        kategori = item["kategori"]
        if kategori in jumlah_kategori:
            jumlah_kategori[kategori] = item["total"]

    data_kategori = [
        {"kategori": kategori, "total": jumlah}
        for kategori, jumlah in jumlah_kategori.items()
    ]

    context = {
        "total_sekolah": total_sekolah,
        "total_sma": total_sma,
        "total_smk": total_smk,
        "total_ma": total_ma,
        "total_provinsi": total_provinsi,
        "rata_rata": rata_rata,
        "sekolah_teratas": sekolah_teratas,
        "data_tahun": data_tahun,
        "data_jenis": data_jenis,
        "data_top": data_top,
        "data_kategori": data_kategori,
    }

    return render(request, "sekolah/dashboard.html", context)


# ==========================================
# PENJELASAN GRAFIK MENGGUNAKAN AI GROQ
# ==========================================

@require_POST
def penjelasan_grafik(request):
    try:
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            return JsonResponse({
                "success": False,
                "message": "API Key Groq belum diatur. Periksa file .env.",
            }, status=500)

        data = json.loads(request.body)

        judul = data.get("judul", "")
        labels = data.get("labels", [])
        values = data.get("values", [])

        if not judul or not labels or not values:
            return JsonResponse({
                "success": False,
                "message": "Data grafik tidak lengkap.",
            }, status=400)

        if (
            not isinstance(labels, list)
            or not isinstance(values, list)
            or len(labels) != len(values)
            or len(labels) > 30
        ):
            return JsonResponse({
                "success": False,
                "message": "Format data grafik tidak valid.",
            }, status=400)

        data_grafik = [
            {"label": str(label), "nilai": value}
            for label, value in zip(labels, values)
        ]

        client = Groq(
            api_key=api_key,
            timeout=30.0,
            max_retries=0,
        )

        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Kamu adalah asisten analisis data pendidikan "
                        "untuk aplikasi PPDB SmartSchool. "
                        "Jelaskan grafik dalam bahasa Indonesia yang "
                        "mudah dipahami mahasiswa dan masyarakat umum. "
                        "Gunakan hanya angka yang diberikan. "
                        "Jangan mengarang data, jangan menyimpulkan "
                        "peluang diterima di sekolah, dan jangan "
                        "menganggap kategori model sebagai jaminan "
                        "kualitas atau kelulusan sekolah. "
                        "Berikan penjelasan berupa ringkasan, "
                        "temuan utama, dan kesimpulan singkat."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Jelaskan grafik berikut.\n"
                        f"Judul grafik: {judul}\n"
                        f"Data grafik: "
                        f"{json.dumps(data_grafik, ensure_ascii=False)}\n\n"
                        "Buat penjelasan yang spesifik terhadap angka "
                        "pada grafik. Gunakan poin-poin yang rapi dan "
                        "hindari penjelasan terlalu panjang."
                    ),
                },
            ],
            temperature=0.4,
            max_completion_tokens=500,
        )

        penjelasan = response.choices[0].message.content

        return JsonResponse({
            "success": True,
            "penjelasan": penjelasan,
        })

    except json.JSONDecodeError:
        return JsonResponse({
            "success": False,
            "message": "Format permintaan data tidak valid.",
        }, status=400)

    except Exception as e:
        return JsonResponse({
            "success": False,
            "message": f"Gagal membuat penjelasan AI: {str(e)}",
        }, status=500)


# ==========================================
# DATA SEKOLAH
# ==========================================

def data_sekolah(request):
    daftar_sekolah = DataSekolah.objects.all()

    keyword = request.GET.get("q", "").strip()
    jenis = request.GET.get("jenis", "")
    provinsi = request.GET.get("provinsi", "")
    tahun = request.GET.get("tahun", "")

    if keyword:
        daftar_sekolah = daftar_sekolah.filter(
            Q(nama_sekolah__icontains=keyword)
            | Q(npsn__icontains=keyword)
            | Q(kab_kota__icontains=keyword)
        )

    if jenis in ["SMA", "SMK", "MA"]:
        daftar_sekolah = daftar_sekolah.filter(jenis=jenis)

    if provinsi:
        daftar_sekolah = daftar_sekolah.filter(provinsi=provinsi)

    if tahun in ["2020", "2021", "2022"]:
        daftar_sekolah = daftar_sekolah.filter(tahun=int(tahun))

    daftar_sekolah = daftar_sekolah.order_by("ranking")

    paginator = Paginator(daftar_sekolah, 15)
    halaman = paginator.get_page(request.GET.get("page"))

    daftar_provinsi = (
        DataSekolah.objects.values_list("provinsi", flat=True)
        .distinct()
        .order_by("provinsi")
    )

    context = {
        "halaman": halaman,
        "daftar_provinsi": daftar_provinsi,
        "keyword": keyword,
        "jenis": jenis,
        "provinsi": provinsi,
        "tahun": tahun,
    }

    return render(request, "sekolah/data_sekolah.html", context)


# ==========================================
# KLASIFIKASI KATEGORI DAYA SAING
# ==========================================

def klasifikasi(request):
    hasil = None
    sekolah_terpilih = None
    pesan_error = None

    if request.method == "POST":
        provinsi = request.POST.get("provinsi", "")
        kab_kota = request.POST.get("kab_kota", "")
        npsn = request.POST.get("npsn", "")
        tahun = request.POST.get("tahun", "")
    else:
        provinsi = request.GET.get("provinsi", "")
        kab_kota = request.GET.get("kab_kota", "")
        npsn = request.GET.get("npsn", "")
        tahun = request.GET.get("tahun", "")

    daftar_provinsi = (
        DataSekolah.objects.values_list("provinsi", flat=True)
        .distinct()
        .order_by("provinsi")
    )

    daftar_kota = DataSekolah.objects.none()
    if provinsi:
        daftar_kota = (
            DataSekolah.objects.filter(provinsi=provinsi)
            .values_list("kab_kota", flat=True)
            .distinct()
            .order_by("kab_kota")
        )

    data_lokasi = DataSekolah.objects.all()
    if provinsi:
        data_lokasi = data_lokasi.filter(provinsi=provinsi)
    if kab_kota:
        data_lokasi = data_lokasi.filter(kab_kota=kab_kota)

    daftar_sekolah = (
        data_lokasi.values("npsn", "nama_sekolah")
        .distinct()
        .order_by("nama_sekolah")
    )

    daftar_tahun = DataSekolah.objects.none()
    if npsn:
        daftar_tahun = (
            data_lokasi.filter(npsn=npsn)
            .values_list("tahun", flat=True)
            .distinct()
            .order_by("tahun")
        )

    if request.method == "POST":
        try:
            if not npsn or not tahun:
                raise ValueError("Silakan pilih nama sekolah dan tahun data.")

            sekolah_terpilih = data_lokasi.get(npsn=npsn, tahun=int(tahun))
            hasil = prediksi_kategori(sekolah_terpilih)

            RiwayatPrediksi.objects.create(
                nama_sekolah=sekolah_terpilih.nama_sekolah,
                npsn=sekolah_terpilih.npsn,
                provinsi=sekolah_terpilih.provinsi,
                kab_kota=sekolah_terpilih.kab_kota,
                nilai_utbk=sekolah_terpilih.nilai_utbk,
                tahun=sekolah_terpilih.tahun,
                jenis=sekolah_terpilih.jenis,
                kategori=hasil,
            )

        except DataSekolah.DoesNotExist:
            pesan_error = "Data sekolah untuk tahun tersebut tidak ditemukan."
        except ValueError as e:
            pesan_error = str(e)
        except FileNotFoundError:
            pesan_error = "File model belum ditemukan. Periksa folder machine_learning."
        except Exception as e:
            pesan_error = f"Terjadi kesalahan saat klasifikasi: {e}"

    context = {
        "daftar_provinsi": daftar_provinsi,
        "daftar_kota": daftar_kota,
        "daftar_sekolah": daftar_sekolah,
        "daftar_tahun": daftar_tahun,
        "provinsi": provinsi,
        "kab_kota": kab_kota,
        "npsn": npsn,
        "tahun": tahun,
        "sekolah_terpilih": sekolah_terpilih,
        "hasil": hasil,
        "pesan_error": pesan_error,
    }

    return render(request, "sekolah/klasifikasi.html", context)


# ==========================================
# REKOMENDASI SEKOLAH (BATCH PREDICTION + PAGINATION)
# ==========================================

def rekomendasi(request):
    daftar_sekolah = DataSekolah.objects.filter(
        ranking__isnull=False,
        tahun__isnull=False,
        jenis__isnull=False,
    )

    provinsi = request.GET.get("provinsi", "").strip()
    jenis = request.GET.get("jenis", "").strip()
    tahun = request.GET.get("tahun", "").strip()
    kategori = request.GET.get("kategori", "").strip()

    if provinsi:
        daftar_sekolah = daftar_sekolah.filter(provinsi=provinsi)

    if jenis in ["SMA", "SMK", "MA"]:
        daftar_sekolah = daftar_sekolah.filter(jenis=jenis)

    if tahun in ["2020", "2021", "2022"]:
        daftar_sekolah = daftar_sekolah.filter(tahun=int(tahun))

    sekolah_list = list(daftar_sekolah.order_by("ranking")[:500])

    hasil_rekomendasi = []
    pesan_error = None

    if sekolah_list:
        try:
            model, metadata = load_model()

            data_input = pd.DataFrame([
                {
                    "Ranking": s.ranking,
                    "Tahun": s.tahun,
                    "Jenis": s.jenis,
                }
                for s in sekolah_list
            ])

            hasil_batch = model.predict(data_input)

            for sekolah, hasil_prediksi in zip(sekolah_list, hasil_batch):
                kategori_str = str(hasil_prediksi)
                if not kategori or kategori_str == kategori:
                    hasil_rekomendasi.append({
                        "sekolah": sekolah,
                        "kategori": kategori_str,
                    })

        except FileNotFoundError:
            pesan_error = "File model belum ditemukan. Periksa folder machine_learning."
        except Exception as e:
            pesan_error = f"Gagal memproses rekomendasi: {str(e)}"

    paginator = Paginator(hasil_rekomendasi, 20)
    halaman = paginator.get_page(request.GET.get("page"))

    daftar_provinsi = (
        DataSekolah.objects.values_list("provinsi", flat=True)
        .distinct()
        .order_by("provinsi")
    )

    context = {
        "halaman": halaman,
        "hasil_rekomendasi": halaman,
        "total_ditemukan": paginator.count,
        "daftar_provinsi": daftar_provinsi,
        "provinsi": provinsi,
        "jenis": jenis,
        "tahun": tahun,
        "kategori": kategori,
        "pesan_error": pesan_error,
    }

    return render(request, "sekolah/rekomendasi.html", context)


# ==========================================
# RIWAYAT PREDIKSI
# ==========================================

def riwayat(request):
    data_riwayat = RiwayatPrediksi.objects.all().order_by("-tanggal_prediksi")

    paginator = Paginator(data_riwayat, 15)
    halaman = paginator.get_page(request.GET.get("page"))

    context = {
        "halaman": halaman,
        "total_riwayat": paginator.count,
    }

    return render(request, "sekolah/riwayat.html", context)


# ==========================================
# TENTANG SISTEM
# ==========================================

def tentang(request):
    return render(request, "sekolah/tentang.html")