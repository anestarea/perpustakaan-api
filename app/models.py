"""
Skema data JSON (Pydantic) untuk validasi OTOMATIS oleh FastAPI.

Tugas pembagian validasi:
- Pydantic/FastAPI : memeriksa TIPE data (mis. tahun harus int,
  nama_peminjam harus string). Bila salah -> otomatis HTTP 422.
- Logika bisnis    : memeriksa NILAI yang masuk akal (judul tidak
  kosong, tahun 1900-2100, stok tidak negatif). Bila salah ->
  HTTP 400 lewat ValidasiError di app/domain/library.py.
"""

from typing import Literal, Optional

from pydantic import BaseModel, Field


class BukuCreate(BaseModel):
    """Body JSON untuk menambah buku baru (POST /buku)."""
    judul: str = Field(..., min_length=1, examples=["Laskar Pelangi"])
    penulis: str = Field(..., min_length=1, examples=["Andrea Hirata"])
    tahun: int = Field(..., examples=[2005])
    stok: int = Field(..., examples=[3])
    jenis: Literal["cetak", "digital"] = "cetak"
    lokasi_rak: Optional[str] = None    # diisi khusus buku cetak
    format_file: Optional[str] = None   # diisi khusus buku digital


class BukuUpdate(BaseModel):
    """Body JSON untuk memperbarui sebagian data buku (PUT /buku/{id}).
    Semua field opsional: yang dikirim saja yang diubah."""
    judul: Optional[str] = None
    penulis: Optional[str] = None
    tahun: Optional[int] = None
    stok: Optional[int] = None
    lokasi_rak: Optional[str] = None
    format_file: Optional[str] = None


class PinjamRequest(BaseModel):
    """Body JSON untuk pinjam/kembalikan buku."""
    nama_peminjam: str = Field(..., min_length=1, examples=["Budi Santoso"])
