import pandas as pd

from django.core.management.base import BaseCommand
from django.conf import settings
from django.db import transaction

from sekolah.models import DataSekolah


class Command(BaseCommand):
    help = "Mengimpor dataset UTBK ke database Django"

    def handle(self, *args, **options):

        file_dataset = settings.BASE_DIR / "dataset" / "dataset_sekolah.csv"

        if not file_dataset.exists():
            self.stdout.write(
                self.style.ERROR("File dataset_sekolah.csv tidak ditemukan!")
            )
            return

        df = pd.read_csv(
            file_dataset,
            dtype={"NPSN": str}
        )

        df = df.dropna(
            subset=[
                "NPSN",
                "Sekolah",
                "Nilai.Total",
                "Provinsi",
                "Kab.Kota",
                "Jenis",
                "Tahun"
            ]
        )

        jumlah_berhasil = 0

        with transaction.atomic():

            for _, row in df.iterrows():

                DataSekolah.objects.update_or_create(
                    npsn=str(row["NPSN"]).strip(),
                    tahun=int(row["Tahun"]),
                    defaults={
                        "nama_sekolah": str(row["Sekolah"]).strip(),
                        "ranking": (
                            int(row["Ranking"])
                            if pd.notna(row["Ranking"])
                            else None
                        ),
                        "nilai_utbk": float(row["Nilai.Total"]),
                        "provinsi": str(row["Provinsi"]).strip(),
                        "kab_kota": str(row["Kab.Kota"]).strip(),
                        "jenis": str(row["Jenis"]).strip().upper(),
                    }
                )

                jumlah_berhasil += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Berhasil mengimpor {jumlah_berhasil} data sekolah!"
            )
        )

        self.stdout.write(
            f"Total data di database: {DataSekolah.objects.count()}"
        )
