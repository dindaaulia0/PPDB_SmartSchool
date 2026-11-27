from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("sekolah/", views.data_sekolah, name="data_sekolah"),
    path("klasifikasi/", views.klasifikasi, name="klasifikasi"),
    path("rekomendasi/", views.rekomendasi, name="rekomendasi"),
    path("riwayat/", views.riwayat, name="riwayat"),
    path("tentang/", views.tentang, name="tentang"),
    path("penjelasan-grafik/", views.penjelasan_grafik, name="penjelasan_grafik"),
]
