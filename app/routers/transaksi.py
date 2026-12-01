"""Endpoint kelompok TRANSAKSI: pinjam, kembalikan, riwayat."""

from fastapi import APIRouter, Depends

from app.database import get_perpus
from app.domain.library import Perpustakaan
from app.models import PinjamRequest

router = APIRouter(tags=["Transaksi"])


@router.post("/buku/{id_buku}/pinjam", status_code=201)
def pinjam_buku(id_buku: int, payload: PinjamRequest,
                perpus: Perpustakaan = Depends(get_perpus)):
    """Meminjam buku. 404 (id tidak ada), 400 (nama kosong),
    409 (stok habis) - ditangani exception handler global."""
    catatan = perpus.pinjam_buku(id_buku, payload.nama_peminjam)
    return {"pesan": "Buku berhasil dipinjam", "data": catatan}


@router.post("/buku/{id_buku}/kembali")
def kembalikan_buku(id_buku: int, payload: PinjamRequest,
                    perpus: Perpustakaan = Depends(get_perpus)):
    """Mengembalikan buku + menghitung denda keterlambatan otomatis
    (polymorphism: aturan cetak & digital berbeda)."""
    catatan = perpus.kembalikan_buku(id_buku, payload.nama_peminjam)
    denda = catatan.get("denda_rp") or 0
    return {
        "pesan": f"Buku dikembalikan. Denda: Rp{denda:,}".replace(",", "."),
        "data": catatan,
    }


@router.get("/riwayat")
def riwayat_transaksi(perpus: Perpustakaan = Depends(get_perpus)):
    """Menampilkan seluruh riwayat peminjaman/pengembalian."""
    data = perpus.ambil_riwayat()
    return {"jumlah": len(data), "data": data}
