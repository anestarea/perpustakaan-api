"""
============================================================
LOGIKA BISNIS PERPUSTAKAAN
============================================================
Kelas Perpustakaan mengelola data SEMENTARA (in-memory) memakai
struktur data dict dan list, sesuai ketentuan tugas.

Modul ini juga mendefinisikan CUSTOM EXCEPTION.
Custom exception dipakai agar lapisan API (app/main.py) tahu
HTTP status code apa yang harus dikembalikan:
    ValidasiError              -> 400 Bad Request
    BukuTidakDitemukanError    -> 404 Not Found
    StokHabisError             -> 409 Conflict
"""

from datetime import datetime, timedelta

from app.domain.items import Buku, BukuCetak, BukuDigital


# ------------------- CUSTOM EXCEPTION -------------------
class ValidasiError(Exception):
    """Input pengguna tidak valid (kosong / di luar jangkauan)."""


class BukuTidakDitemukanError(Exception):
    """ID buku / catatan transaksi tidak ada di dalam data."""


class StokHabisError(Exception):
    """Meminjam buku saat stoknya sudah 0."""


class Perpustakaan:
    """Pusat logika bisnis: CRUD buku + peminjaman + statistik."""

    def __init__(self):
        # STRUKTUR DATA #1: DICT (kunci = id buku, nilai = objek Buku)
        # Keuntungan: pencarian berdasarkan id sangat cepat.
        self._koleksi: dict[int, Buku] = {}

        # STRUKTUR DATA #2: LIST untuk riwayat transaksi (urutan tersimpan)
        self._riwayat: list[dict] = []

        # Counter id otomatis: 1, 2, 3, ... (operator aritmatika)
        self._id_berikutnya = 1

    # ---------- helper privat ----------
    def _id_baru(self) -> int:
        id_buku = self._id_berikutnya
        self._id_berikutnya += 1
        return id_buku

    # ================= CREATE =================
    def tambah_buku(self, data: dict) -> Buku:
        """Menambah buku baru setelah melewati validasi manual."""
        judul = str(data.get("judul") or "").strip()
        penulis = str(data.get("penulis") or "").strip()
        tahun = data.get("tahun")
        stok = data.get("stok")
        jenis = data.get("jenis", "cetak")

        # ---- Validasi manual (percabangan if/elif/else) ----
        if judul == "":
            raise ValidasiError("Judul tidak boleh kosong")
        if penulis == "":
            raise ValidasiError("Penulis tidak boleh kosong")
        if not isinstance(tahun, int) or tahun < 1900 or tahun > 2100:
            raise ValidasiError("Tahun harus angka antara 1900 sampai 2100")
        if not isinstance(stok, int) or stok < 0:
            raise ValidasiError("Stok harus angka 0 atau lebih")

        # Membuat objek subclass yang tepat (perulangan tidak perlu di sini)
        if jenis == "digital":
            buku = BukuDigital(
                self._id_baru(), judul, penulis, tahun, stok,
                format_file=data.get("format_file") or "PDF",
            )
        elif jenis == "cetak":
            buku = BukuCetak(
                self._id_baru(), judul, penulis, tahun, stok,
                lokasi_rak=data.get("lokasi_rak") or "-",
            )
        else:
            raise ValidasiError("Jenis hanya boleh 'cetak' atau 'digital'")

        self._koleksi[buku.id_buku] = buku
        return buku

    # ================= READ =================
    def ambil_semua(self, kata_kunci: str = "", jenis: str = "") -> list[Buku]:
        """Mengambil semua buku; dapat disaring kata kunci dan/atau jenis."""
        hasil: list[Buku] = []
        kata = kata_kunci.strip().lower()
        jenis = jenis.strip().lower()

        # PERULANGAN for + percabangan if (operator logika 'and' / 'or')
        for buku in self._koleksi.values():
            cocok_kata = (kata == ""
                          or kata in buku.judul.lower()
                          or kata in buku.penulis.lower())
            cocok_jenis = (jenis == ""
                           or buku.ke_kamus()["jenis"] == jenis)
            if cocok_kata and cocok_jenis:
                hasil.append(buku)
        return hasil

    def ambil_by_id(self, id_buku: int) -> Buku:
        """Cari 1 buku. dict.get() aman (tidak crash bila kunci tidak ada)."""
        buku = self._koleksi.get(id_buku)
        if buku is None:
            raise BukuTidakDitemukanError(
                f"Buku dengan id {id_buku} tidak ditemukan")
        return buku

    # ================= UPDATE =================
    def perbarui_buku(self, id_buku: int, data_baru: dict) -> Buku:
        """Memperbarui sebagian field buku (judul/penulis/tahun/stok/dll)."""
        buku = self.ambil_by_id(id_buku)   # bisa memicu 404

        if "judul" in data_baru:
            judul = str(data_baru["judul"] or "").strip()
            if judul == "":
                raise ValidasiError("Judul tidak boleh kosong")
            buku.judul = judul

        if "penulis" in data_baru:
            penulis = str(data_baru["penulis"] or "").strip()
            if penulis == "":
                raise ValidasiError("Penulis tidak boleh kosong")
            buku.penulis = penulis

        if "tahun" in data_baru:
            tahun = data_baru["tahun"]
            if not isinstance(tahun, int) or tahun < 1900 or tahun > 2100:
                raise ValidasiError("Tahun harus angka antara 1900 sampai 2100")
            buku.tahun = tahun

        if "stok" in data_baru:
            stok = data_baru["stok"]
            if not isinstance(stok, int) or stok < 0:
                raise ValidasiError("Stok harus angka 0 atau lebih")
            buku.stok = stok   # lewat property setter (encapsulation)

        if "lokasi_rak" in data_baru and isinstance(buku, BukuCetak):
            buku.lokasi_rak = str(data_baru["lokasi_rak"] or "-")

        if "format_file" in data_baru and isinstance(buku, BukuDigital):
            buku.format_file = str(data_baru["format_file"] or "PDF")

        return buku

    # ================= DELETE =================
    def hapus_buku(self, id_buku: int) -> dict:
        buku = self.ambil_by_id(id_buku)   # bisa memicu 404
        del self._koleksi[id_buku]
        return {"pesan": f"Buku '{buku.judul}' berhasil dihapus"}

    # ================= PINJAM =================
    def pinjam_buku(self, id_buku: int, nama_peminjam: str) -> dict:
        buku = self.ambil_by_id(id_buku)

        nama = str(nama_peminjam or "").strip()
        if nama == "":
            raise ValidasiError("Nama peminjam tidak boleh kosong")
        if buku.stok == 0:
            raise StokHabisError(
                f"Stok buku '{buku.judul}' habis, tidak bisa dipinjam")

        # Sisa stok dikurangi 1 (lewat setter -> tervalidasi)
        buku.stok = buku.stok - 1
        buku.jumlah_dipinjam += 1

        catatan = {
            "id_transaksi": len(self._riwayat) + 1,
            "id_buku": id_buku,
            "judul": buku.judul,
            "peminjam": nama,
            "tanggal_pinjam": datetime.now().isoformat(timespec="seconds"),
            "tanggal_kembali": None,
            "lama_pinjam_hari": None,
            "hari_terlambat": None,
            "denda_rp": None,
            "status": "dipinjam",
        }
        self._riwayat.append(catatan)
        return catatan

    # ================= KEMBALIKAN =================
    def kembalikan_buku(self, id_buku: int, nama_peminjam: str) -> dict:
        buku = self.ambil_by_id(id_buku)

        nama = str(nama_peminjam or "").strip()
        if nama == "":
            raise ValidasiError("Nama peminjam tidak boleh kosong")

        # PERULANGAN: cari transaksi AKTIF yang cocok (id + nama peminjam)
        transaksi = None
        for catatan in self._riwayat:
            if (catatan["id_buku"] == id_buku
                    and catatan["peminjam"].lower() == nama.lower()
                    and catatan["status"] == "dipinjam"):
                transaksi = catatan
                break

        if transaksi is None:
            raise BukuTidakDitemukanError(
                f"Tidak ada catatan peminjaman '{buku.judul}' oleh "
                f"'{nama}' yang masih aktif")

        # try-catch: tanggal tersimpan sebagai teks ISO-8601. Bila formatnya
        # rusak, jangan sampai aplikasi crash -> ubah menjadi ValidasiError
        # yang diterjemahkan menjadi HTTP 400 oleh exception handler global.
        try:
            tanggal_pinjam = datetime.fromisoformat(transaksi["tanggal_pinjam"])
        except (ValueError, TypeError):
            raise ValidasiError(
                "Format tanggal pada catatan transaksi tidak valid")

        # Hitung selisih hari (operator aritmatika pada tanggal)
        lama_pinjam = (datetime.now() - tanggal_pinjam).days

        # Hitung keterlambatan terhadap batas sesuai jenis buku
        hari_terlambat = lama_pinjam - buku.MAKS_HARI_PINJAM
        if hari_terlambat < 0:
            hari_terlambat = 0

        # POLYMORPHISM: cetak & digital menghitung denda dengan cara berbeda
        denda = buku.hitung_denda(hari_terlambat)

        transaksi["tanggal_kembali"] = datetime.now().isoformat(timespec="seconds")
        transaksi["lama_pinjam_hari"] = lama_pinjam
        transaksi["hari_terlambat"] = hari_terlambat
        transaksi["denda_rp"] = denda
        transaksi["status"] = "kembali"

        buku.stok = buku.stok + 1   # stok dikembalikan
        return transaksi

    # ================= STATISTIK & RIWAYAT =================
    def statistik(self) -> dict:
        """Meringkas koleksi dengan perulangan + akumulasi."""
        total_stok = 0
        jumlah_per_jenis = {"cetak": 0, "digital": 0}

        for buku in self._koleksi.values():
            total_stok += buku.stok
            jenis = buku.ke_kamus()["jenis"]
            jumlah_per_jenis[jenis] += 1

        transaksi_aktif = 0
        for catatan in self._riwayat:
            if catatan["status"] == "dipinjam":
                transaksi_aktif += 1

        return {
            "total_judul": len(self._koleksi),
            "total_stok_tersedia": total_stok,
            "jumlah_buku_cetak": jumlah_per_jenis["cetak"],
            "jumlah_buku_digital": jumlah_per_jenis["digital"],
            "transaksi_aktif": transaksi_aktif,
            "total_transaksi": len(self._riwayat),
        }

    def ambil_riwayat(self) -> list[dict]:
        """Salinan riwayat (dict bawaan list() membuat salinan baru)."""
        return list(self._riwayat)

    # ================= DATA CONTOH =================
    def isi_data_contoh(self) -> None:
        """Mengisi 6 buku contoh + 2 transaksi lama untuk keperluan demo."""
        if len(self._koleksi) > 0:
            return   # hindari data dobel bila dipanggil dua kali

        daftar_contoh = [
            {"judul": "Laskar Pelangi", "penulis": "Andrea Hirata",
             "tahun": 2005, "stok": 3, "jenis": "cetak", "lokasi_rak": "A1"},
            {"judul": "Clean Code", "penulis": "Robert C. Martin",
             "tahun": 2008, "stok": 2, "jenis": "cetak", "lokasi_rak": "B2"},
            {"judul": "Belajar Python dari Nol", "penulis": "Tim Codemy",
             "tahun": 2021, "stok": 5, "jenis": "digital", "format_file": "PDF"},
            {"judul": "Bumi", "penulis": "Tere Liye",
             "tahun": 2014, "stok": 4, "jenis": "cetak", "lokasi_rak": "A3"},
            {"judul": "Docker untuk Pemula", "penulis": "Andi Developer",
             "tahun": 2023, "stok": 10, "jenis": "digital", "format_file": "EPUB"},
            {"judul": "Algoritma dan Struktur Data", "penulis": "Budi Rahardjo",
             "tahun": 2019, "stok": 2, "jenis": "cetak", "lokasi_rak": "C1"},
        ]
        for data in daftar_contoh:      # perulangan
            self.tambah_buku(data)

        # Simulasi 2 peminjaman LAMA (10 hari lalu) supaya demo pengembalian
        # bisa menunjukkan denda > 0 dengan hasil BERBEDA (polymorphism):
        #   - buku cetak id 2  : telat 3 hari x Rp1.000 = Rp3.000
        #   - buku digital id 3: telat 7 hari x Rp500   = Rp3.500 -> dibatasi Rp2.000
        self.pinjam_buku(2, "Budi Santoso")
        self.pinjam_buku(3, "Andi Wijaya")
        self._riwayat[0]["tanggal_pinjam"] = (
            datetime.now() - timedelta(days=10)).isoformat(timespec="seconds")
        self._riwayat[1]["tanggal_pinjam"] = (
            datetime.now() - timedelta(days=10)).isoformat(timespec="seconds")
