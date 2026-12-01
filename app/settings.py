"""
============================================================
KONFIGURASI APLIKASI (SETTINGS)
============================================================
Konfigurasi dibaca dari ENVIRONMENT VARIABLE (prinsip
"12-factor app" yang dipakai aplikasi profesional):

    - Nilai default aman dipakai tanpa env var apa pun.
    - Di Docker, env var bisa diubah TANPA mengubah kode
      (lihat bagian environment di docker-compose.yml).

Contoh pemakaian:
    DEBUG=true ISI_DATA_CONTOH=false uvicorn app.main:app --port 8000
"""

import os


def _jadi_bool(nilai: str | None, default: bool) -> bool:
    """Konversi teks env var ('true'/'1'/'yes') menjadi boolean."""
    if nilai is None:
        return default
    return nilai.strip().lower() in ("1", "true", "yes", "y", "on")


class Settings:
    """Kumpulan konfigurasi aplikasi."""

    def __init__(self) -> None:
        self.nama_aplikasi: str = os.getenv("NAMA_APLIKASI", "API Perpustakaan")
        self.versi: str = "2.1.0"
        self.debug: bool = _jadi_bool(os.getenv("DEBUG"), False)
        self.isi_data_contoh: bool = _jadi_bool(os.getenv("ISI_DATA_CONTOH"), True)


# Satu objek settings dipakai seluruh aplikasi (singleton sederhana)
settings = Settings()
