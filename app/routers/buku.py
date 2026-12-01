"""Endpoint kelompok BUKU: CRUD di bawah prefix /buku.

Perhatikan: endpoint di sini TIDAK berisi try-catch.
Penanganan error dilakukan TERPUSAT lewat exception handler
global di app/main.py -> kode route tetap ramping dan bersih.

Fitur profesional pada daftar buku (GET /buku):
    ?q=                  pencarian judul/penulis
    ?jenis=cetak|digital filter jenis
    ?urutkan=id|judul|penulis|tahun|stok   sorting
    ?arah=naik|turun     arah sorting
    ?halaman=1&jumlah_per_halaman=10       pagination
"""

import math

from fastapi import APIRouter, Depends, HTTPException, Query

from app.database import get_perpus
from app.domain.items import Buku
from app.domain.library import Perpustakaan
from app.models import BukuCreate, BukuUpdate

router = APIRouter(prefix="/buku", tags=["Buku"])

# Field yang boleh dipakai untuk sorting (whitelist, mencegah error)
FIELD_URUT = {"id", "judul", "penulis", "tahun", "stok"}


def _kunci_urut(buku: Buku, field: str):
    """Mengambil nilai atribut untuk sorting (id -> id_buku)."""
    nilai = getattr(buku, "id_buku" if field == "id" else field)
    return nilai.lower() if isinstance(nilai, str) else nilai


@router.get("")
def daftar_buku(
    q: str = "",
    jenis: str = "",
    urutkan: str = "id",
    arah: str = "naik",
    halaman: int = Query(1, ge=1, description="Nomor halaman, mulai 1"),
    jumlah_per_halaman: int = Query(10, ge=1, le=100, description="Maks 100"),
    perpus: Perpustakaan = Depends(get_perpus),
):
    """Daftar buku dengan pencarian, filter, sorting, dan pagination."""
    # ---- Validasi parameter query (percabangan + HTTP 400) ----
    if jenis and jenis not in ("cetak", "digital"):
        raise HTTPException(
            status_code=400,
            detail="Parameter jenis hanya boleh 'cetak' atau 'digital'")
    if urutkan not in FIELD_URUT:
        raise HTTPException(
            status_code=400,
            detail=f"Parameter urutkan hanya boleh: {', '.join(sorted(FIELD_URUT))}")
    if arah not in ("naik", "turun"):
        raise HTTPException(
            status_code=400,
            detail="Parameter arah hanya boleh 'naik' atau 'turun'")

    # ---- Ambil data (filter di lapisan domain) ----
    hasil = perpus.ambil_semua(kata_kunci=q, jenis=jenis)

    # ---- Sorting (fungsi sorted + lambda sebagai kunci) ----
    hasil = sorted(
        hasil,
        key=lambda b: _kunci_urut(b, urutkan),
        reverse=(arah == "turun"),
    )

    # ---- Pagination (operator aritmatika + slicing list) ----
    total = len(hasil)
    awal = (halaman - 1) * jumlah_per_halaman
    potongan = hasil[awal: awal + jumlah_per_halaman]

    return {
        "data": [buku.ke_kamus() for buku in potongan],
        "meta": {
            "halaman": halaman,
            "jumlah_per_halaman": jumlah_per_halaman,
            "total_data": total,
            "total_halaman": math.ceil(total / jumlah_per_halaman),
        },
    }


@router.get("/{id_buku}")
def detail_buku(id_buku: int, perpus: Perpustakaan = Depends(get_perpus)):
    """Mengambil 1 buku. 404 bila id tidak ditemukan."""
    return perpus.ambil_by_id(id_buku).ke_kamus()


@router.post("", status_code=201)
def tambah_buku(payload: BukuCreate, perpus: Perpustakaan = Depends(get_perpus)):
    """Menambah buku baru. 400 bila validasi bisnis gagal."""
    buku = perpus.tambah_buku(payload.model_dump())
    return {"pesan": "Buku berhasil ditambahkan", "data": buku.ke_kamus()}


@router.put("/{id_buku}")
def perbarui_buku(id_buku: int, payload: BukuUpdate,
                  perpus: Perpustakaan = Depends(get_perpus)):
    """Memperbarui sebagian data buku. 404/400 bila gagal."""
    buku = perpus.perbarui_buku(
        id_buku, payload.model_dump(exclude_unset=True))
    return {"pesan": "Data buku berhasil diperbarui", "data": buku.ke_kamus()}


@router.delete("/{id_buku}")
def hapus_buku(id_buku: int, perpus: Perpustakaan = Depends(get_perpus)):
    """Menghapus buku. 404 bila id tidak ditemukan."""
    return perpus.hapus_buku(id_buku)
