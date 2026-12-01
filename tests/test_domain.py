"""
============================================================
UNIT TEST: logika domain (OOP + business logic) - tanpa HTTP
============================================================
Menguji bagian rubrik #1: variabel, operator, function,
struktur data, dan pilar OOP (encapsulation, inheritance,
polymorphism).
"""

import pytest

from app.domain.items import Buku, BukuCetak, BukuDigital
from app.domain.library import (
    BukuTidakDitemukanError,
    Perpustakaan,
    StokHabisError,
    ValidasiError,
)


# ================= ENCAPSULATION =================
def test_setter_stok_menolak_nilai_minus(perpus_baru):
    """Property setter harus menolak stok minus (encapsulation)."""
    buku = perpus_baru.ambil_by_id(1)
    with pytest.raises(ValueError):
        buku.stok = -5


def test_setter_stok_menerima_nilai_valid(perpus_baru):
    buku = perpus_baru.ambil_by_id(1)
    buku.stok = 10
    assert buku.stok == 10


# ================= INHERITANCE =================
def test_subclass_mewarisi_kelas_induk():
    cetak = BukuCetak(1, "A", "P", 2020, 1, "R1")
    digital = BukuDigital(2, "B", "P", 2020, 1, "PDF")
    assert isinstance(cetak, Buku)
    assert isinstance(digital, Buku)


def test_aturan_pinjam_berbeda_per_jenis():
    """Atribut kelas dioverride di subclass."""
    cetak = BukuCetak(1, "A", "P", 2020, 1, "R1")
    digital = BukuDigital(2, "B", "P", 2020, 1, "PDF")
    assert cetak.MAKS_HARI_PINJAM == 7
    assert digital.MAKS_HARI_PINJAM == 3


# ================= POLYMORPHISM =================
def test_denda_buku_cetak_tanpa_batas():
    cetak = BukuCetak(1, "Test", "Penulis", 2020, 1, "A1")
    assert cetak.hitung_denda(0) == 0
    assert cetak.hitung_denda(-3) == 0
    assert cetak.hitung_denda(3) == 3_000        # 3 x Rp1.000
    assert cetak.hitung_denda(100) == 100_000    # tanpa batas maksimum


def test_denda_buku_digital_dibatasi():
    digital = BukuDigital(2, "Test", "Penulis", 2020, 1, "PDF")
    assert digital.hitung_denda(2) == 1_000      # 2 x Rp500
    assert digital.hitung_denda(10) == 2_000     # Rp5.000 -> dibatasi Rp2.000


def test_deskripsi_berbeda_antar_subclass():
    cetak = BukuCetak(1, "A", "P", 2020, 1, "R1")
    digital = BukuDigital(2, "B", "P", 2020, 1, "PDF")
    assert "rak" in cetak.deskripsi().lower()
    assert "digital" in digital.deskripsi().lower()
    assert cetak.deskripsi() != digital.deskripsi()


# ================= LOGIKA BISNIS =================
def test_tambah_buku_membuat_subclass_yang_tepat(perpus_baru):
    jumlah_awal = perpus_baru.statistik()["total_judul"]
    buku = perpus_baru.tambah_buku(
        {"judul": "Baru", "penulis": "P", "tahun": 2024, "stok": 2,
         "jenis": "digital"})
    assert isinstance(buku, BukuDigital)
    assert perpus_baru.statistik()["total_judul"] == jumlah_awal + 1


@pytest.mark.parametrize("data_salah", [
    {"judul": "   ", "penulis": "P", "tahun": 2024, "stok": 1},          # judul kosong
    {"judul": "A", "penulis": "", "tahun": 2024, "stok": 1},             # penulis kosong
    {"judul": "A", "penulis": "P", "tahun": 1700, "stok": 1},            # tahun < 1900
    {"judul": "A", "penulis": "P", "tahun": 2024, "stok": -1},           # stok minus
    {"judul": "A", "penulis": "P", "tahun": 2024, "stok": 1,
     "jenis": "majalah"},                                                 # jenis tak dikenal
])
def test_tambah_buku_ditolak_validasi(perpus_baru, data_salah):
    with pytest.raises(ValidasiError):
        perpus_baru.tambah_buku(data_salah)


def test_ambil_by_id_tidak_ditemukan(perpus_baru):
    with pytest.raises(BukuTidakDitemukanError):
        perpus_baru.ambil_by_id(999)


def test_pinjam_mengurangi_stok_dan_mencatat_riwayat(perpus_baru):
    stok_awal = perpus_baru.ambil_by_id(1).stok
    catatan = perpus_baru.pinjam_buku(1, "Sari")
    assert perpus_baru.ambil_by_id(1).stok == stok_awal - 1
    assert catatan["status"] == "dipinjam"
    assert len(perpus_baru.ambil_riwayat()) == 3     # 2 contoh + 1 baru


def test_pinjam_nama_kosong_ditolak(perpus_baru):
    with pytest.raises(ValidasiError):
        perpus_baru.pinjam_buku(1, "   ")


def test_pinjam_stok_habis_ditolak(perpus_baru):
    buku = perpus_baru.tambah_buku(
        {"judul": "Langka", "penulis": "P", "tahun": 2024, "stok": 0})
    with pytest.raises(StokHabisError):
        perpus_baru.pinjam_buku(buku.id_buku, "Sari")


def test_kembalikan_buku_cetak_menghitung_denda(perpus_baru):
    """Data contoh: buku 2 dipinjam 10 hari lalu (maks 7) -> telat 3 hari."""
    stok_awal = perpus_baru.ambil_by_id(2).stok
    hasil = perpus_baru.kembalikan_buku(2, "Budi Santoso")
    assert hasil["lama_pinjam_hari"] == 10
    assert hasil["hari_terlambat"] == 3
    assert hasil["denda_rp"] == 3_000
    assert hasil["status"] == "kembali"
    assert perpus_baru.ambil_by_id(2).stok == stok_awal + 1


def test_kembalikan_buku_digital_denda_dibatasi(perpus_baru):
    """Data contoh: buku 3 (digital) dipinjam 10 hari lalu (maks 3)."""
    hasil = perpus_baru.kembalikan_buku(3, "Andi Wijaya")
    assert hasil["hari_terlambat"] == 7
    assert hasil["denda_rp"] == 2_000                # dibatasi maksimum


def test_kembalikan_tanpa_transaksi_aktif(perpus_baru):
    with pytest.raises(BukuTidakDitemukanError):
        perpus_baru.kembalikan_buku(1, "Orang Asing")


def test_filter_kata_kunci_dan_jenis(perpus_baru):
    assert len(perpus_baru.ambil_semua()) == 6
    assert len(perpus_baru.ambil_semua(kata_kunci="python")) == 1
    assert len(perpus_baru.ambil_semua(jenis="digital")) == 2


def test_statistik_konsisten(perpus_baru):
    s = perpus_baru.statistik()
    assert s["total_judul"] == 6
    assert s["jumlah_buku_cetak"] == 4
    assert s["jumlah_buku_digital"] == 2
    assert s["transaksi_aktif"] == 2                 # dari data contoh
