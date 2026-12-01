# ============================================================
# Dockerfile MULTI-STAGE - API Perpustakaan (edisi expert)
# ============================================================
# Kenapa multi-stage?
#   Stage 1 (builder) : memasang dependensi ke folder sementara.
#   Stage 2 (runtime) : hanya menyalin HASILnya - bersih dari
#                       pip, cache, dan tool build -> image lebih
#                       KECIL & lebih AMAN.
#
# Trik efisiensi lain: requirements di-COPY duluan agar Docker
# memakai layer CACHE (install tidak diulang bila hanya kode
# aplikasi yang berubah).
# ============================================================

# ---------- STAGE 1: BUILDER ----------
FROM python:3.12-slim AS builder

WORKDIR /install
COPY requirements.txt .
# --prefix: paket dipasang ke folder khusus, bukan ke sistem builder
RUN pip install --no-cache-dir --prefix=/install/deps -r requirements.txt

# ---------- STAGE 2: RUNTIME ----------
FROM python:3.12-slim

# Metadata image (ganti dengan nama/NIM kamu)
LABEL author="Mahasiswa" \
      description="API Perpustakaan - Proyek Tugas Terstruktur" \
      version="2.0.0"

# Env var praktik terbaik:
#   PYTHONDONTWRITEBYTECODE -> tidak membuat file .pyc di image
#   PYTHONUNBUFFERED        -> log muncul real-time (penting untuk docker logs)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# KEAMANAN: jangan jalankan aplikasi sebagai root - buat user khusus
RUN useradd --create-home appuser

WORKDIR /app

# Ambil hasil install dependensi dari stage builder
COPY --from=builder /install/deps /usr/local

# Copy kode aplikasi
COPY app ./app

# Ganti ke user non-root untuk menjalankan aplikasi
USER appuser

# Port yang dibuka aplikasi di dalam container
EXPOSE 8000

# HEALTHCHECK: Docker memantau aplikasi tiap 30 detik.
# Bila /health gagal, container ditandai "unhealthy" (terlihat di docker ps).
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3).status == 200 else 1)"]

# Perintah saat container start.
# --host 0.0.0.0 WAJIB agar server bisa diakses DARI LUAR container.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
