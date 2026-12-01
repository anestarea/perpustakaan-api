"""Endpoint kelompok UMUM: antarmuka web, info API, health, statistik."""

from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse

from app.database import get_perpus
from app.domain.library import Perpustakaan
from app.settings import settings

router = APIRouter(tags=["Umum"])

# Dicatat saat aplikasi dimuat -> dipakai menghitung uptime
_WAKTU_MULAI = datetime.now()

# Lokasi file antarmuka web (app/static/index.html)
_BERKAS_INDEX = Path(__file__).resolve().parent.parent / "static" / "index.html"


@router.get("/", include_in_schema=False)
def antarmuka_web():
    """Menyajikan halaman web (HTML/CSS/JS murni) yang memanggil
    REST API ini lewat fetch() dengan URL relatif."""
    return HTMLResponse(_BERKAS_INDEX.read_text(encoding="utf-8"))


@router.get("/api-info")
def info_api():
    """Info API beserta daftar endpoint yang tersedia (JSON)."""
    return {
        "aplikasi": settings.nama_aplikasi,
        "versi": settings.versi,
        "dokumentasi_interaktif": "/docs",
        "antarmuka_web": "/",
        "endpoint": {
            "lihat_semua_buku": "GET /buku",
            "cari_buku": "GET /buku?q=kata-kunci",
            "filter_jenis": "GET /buku?jenis=cetak",
            "paginasi_sorting": "GET /buku?halaman=1&jumlah_per_halaman=5&urutkan=tahun&arah=turun",
            "detail_buku": "GET /buku/{id}",
            "tambah_buku": "POST /buku",
            "ubah_buku": "PUT /buku/{id}",
            "hapus_buku": "DELETE /buku/{id}",
            "pinjam_buku": "POST /buku/{id}/pinjam",
            "kembalikan_buku": "POST /buku/{id}/kembali",
            "riwayat": "GET /riwayat",
            "statistik": "GET /statistik",
        },
    }


@router.get("/health")
def cek_kesehatan():
    """Health check - dipakai juga oleh HEALTHCHECK Docker.

    Menampilkan uptime: berapa lama aplikasi sudah berjalan.
    """
    uptime_detik = (datetime.now() - _WAKTU_MULAI).total_seconds()
    return {
        "status": "ok",
        "versi": settings.versi,
        "uptime_detik": round(uptime_detik, 1),
        "pesan": "API berjalan normal",
    }


@router.get("/statistik")
def statistik_perpustakaan(perpus: Perpustakaan = Depends(get_perpus)):
    """Ringkasan koleksi perpustakaan."""
    return perpus.statistik()
