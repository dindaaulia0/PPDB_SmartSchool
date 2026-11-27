import pandas as pd
import numpy as np
import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)

# Melatih, menguji, dan mengevaluasi modelx
# Lokasi folder proyek
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset"
MODEL_DIR = BASE_DIR / "machine_learning"

# Membaca dataset
df = pd.read_csv(DATASET_DIR / "dataset_sekolah.csv")

# Menghapus data yang tidak lengkap
df = df.dropna(
    subset=["Ranking", "Nilai.Total", "Tahun", "Jenis"]
).copy()

# Menentukan batas kategori berdasarkan nilai UTBK
batas_rendah = df["Nilai.Total"].quantile(1/3)
batas_tinggi = df["Nilai.Total"].quantile(2/3)

# Membuat kategori daya saing
df["Kategori"] = pd.cut(
    df["Nilai.Total"],
    bins=[
        -np.inf,
        batas_rendah,
        batas_tinggi,
        np.inf
    ],
    labels=["Rendah", "Sedang", "Tinggi"]
)

# Fitur yang digunakan model
X = df[["Ranking", "Tahun", "Jenis"]]

# Target klasifikasi
y = df["Kategori"]

# Membagi data training dan testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Preprocessing fitur kategori
preprocessor = ColumnTransformer(
    transformers=[
        (
            "jenis",
            OneHotEncoder(handle_unknown="ignore"),
            ["Jenis"]
        )
    ],
    remainder="passthrough"
)

# Membuat model Random Forest
model = Pipeline(
    steps=[
        ("preprocessing", preprocessor),
        (
            "classifier",
            RandomForestClassifier(
                n_estimators=200,
                random_state=42,
                class_weight="balanced"
            )
        )
    ]
)

# Melatih model
model.fit(X_train, y_train)

# Prediksi data testing
y_pred = model.predict(X_test)

# Evaluasi model
akurasi = accuracy_score(y_test, y_pred)

print("=" * 50)
print("HASIL KLASIFIKASI RANDOM FOREST")
print("=" * 50)

print("\nJumlah data:", len(df))
print("Data training:", len(X_train))
print("Data testing:", len(X_test))

print("\nBatas kategori:")
print(f"Rendah  : <= {batas_rendah:.3f}")
print(f"Sedang  : {batas_rendah:.3f} sampai {batas_tinggi:.3f}")
print(f"Tinggi  : > {batas_tinggi:.3f}")

print("\nAkurasi:")
print(f"{akurasi * 100:.2f}%")

print("\nClassification Report:")
print(classification_report(
    y_test,
    y_pred,
    labels=["Rendah", "Sedang", "Tinggi"],
    zero_division=0
))

# Confusion Matrix
cm = confusion_matrix(
    y_test,
    y_pred,
    labels=["Rendah", "Sedang", "Tinggi"]
)

disp = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=["Rendah", "Sedang", "Tinggi"]
)

disp.plot(cmap="Blues", values_format="d")
plt.title("Confusion Matrix Random Forest")
plt.tight_layout()

plt.savefig(
    MODEL_DIR / "confusion_matrix.png",
    dpi=300
)

plt.close()

# Menyimpan model
joblib.dump(
    model,
    MODEL_DIR / "model_klasifikasi.joblib"
)

# Menyimpan metadata kategori
metadata = {
    "batas_rendah": float(batas_rendah),
    "batas_tinggi": float(batas_tinggi),
    "akurasi": float(akurasi),
    "fitur": ["Ranking", "Tahun", "Jenis"]
}

joblib.dump(
    metadata,
    MODEL_DIR / "metadata_model.joblib"
)

print("\nModel berhasil diperbarui!")
print("File model: model_klasifikasi.joblib")
print("File metadata: metadata_model.joblib")
print("File evaluasi: confusion_matrix.png")
