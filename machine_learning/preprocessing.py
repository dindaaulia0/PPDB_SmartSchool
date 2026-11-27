import pandas as pd
from pathlib import Path

# Membersihkan dan menggabungkan dataset
# Lokasi folder proyek
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset"

# Membaca dataset UTBK setiap tahun
df_2020 = pd.read_csv(DATASET_DIR / "top2020.csv", dtype={"NPSN": str})
df_2021 = pd.read_csv(DATASET_DIR / "top2021.csv", dtype={"NPSN": str})
df_2022 = pd.read_csv(DATASET_DIR / "top2022.csv", dtype={"NPSN": str})

# Menyamakan nama dan susunan kolom
kolom = [
    "Ranking",
    "NPSN",
    "Sekolah",
    "Nilai.Total",
    "Provinsi",
    "Kab.Kota",
    "Jenis"
]

df_2020 = df_2020[kolom].copy()
df_2021 = df_2021[kolom].copy()
df_2022 = df_2022[kolom].copy()

# Menambahkan informasi tahun
df_2020["Tahun"] = 2020
df_2021["Tahun"] = 2021
df_2022["Tahun"] = 2022

# Menggabungkan seluruh dataset
df = pd.concat(
    [df_2020, df_2021, df_2022],
    ignore_index=True
)

# Membersihkan data teks
kolom_teks = ["NPSN", "Sekolah", "Provinsi", "Kab.Kota", "Jenis"]

for kolom_nama in kolom_teks:
    df[kolom_nama] = df[kolom_nama].astype("string").str.strip()

# Menyeragamkan jenis sekolah
df["Jenis"] = df["Jenis"].str.upper()

# Mengubah kolom numerik
df["Ranking"] = pd.to_numeric(df["Ranking"], errors="coerce")
df["Nilai.Total"] = pd.to_numeric(
    df["Nilai.Total"], errors="coerce"
)

# Mengambil data SMA, SMK, dan MA saja
df = df[df["Jenis"].isin(["SMA", "SMK", "MA"])].copy()

# Menghapus data yang tidak memiliki informasi utama
df = df.dropna(
    subset=[
        "NPSN",
        "Sekolah",
        "Nilai.Total",
        "Provinsi",
        "Kab.Kota",
        "Jenis"
    ]
)

# Menghapus duplikasi sekolah pada tahun yang sama
df = df.drop_duplicates(
    subset=["NPSN", "Tahun"],
    keep="first"
)

# Mengurutkan data berdasarkan tahun dan peringkat
df = df.sort_values(
    by=["Tahun", "Ranking"]
).reset_index(drop=True)

# Menyimpan dataset hasil preprocessing
output_file = DATASET_DIR / "dataset_sekolah.csv"
df.to_csv(output_file, index=False)

# Menampilkan hasil pengolahan
print("PREPROCESSING DATASET UTBK BERHASIL")
print("=" * 45)

print("Jumlah seluruh data :", len(df))
print("Jumlah sekolah unik :", df["NPSN"].nunique())
print("Jumlah tahun        :", df["Tahun"].nunique())

print("\nJumlah data berdasarkan tahun:")
print(df["Tahun"].value_counts().sort_index())

print("\nJumlah data berdasarkan jenis sekolah:")
print(df["Jenis"].value_counts())

print("\nJumlah data kosong:")
print(df.isnull().sum())

print("\nContoh hasil dataset:")
print(df.head())

print("\nDataset berhasil disimpan di:")
print(output_file)
