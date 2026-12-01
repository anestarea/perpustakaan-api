"""
============================================================
LAPISAN PENYIMPANAN DATA (IN-MEMORY) + DEPENDENCY INJECTION
============================================================
Sesuai ketentuan tugas, data dikelola SEMENTARA memakai
struktur data list & dict (tanpa database).

Fungsi get_perpus() adalah "dependency" ala FastAPI:
setiap endpoint menerima objek Perpustakaan lewat parameter
(Depends), bukan meng-import langsung. Manfaatnya:
  1. Kode lebih mudah DI-TEST: unit test bisa mengganti
     objeknya dengan instance baru yang bersih.
  2. Kode lebih fleksibel: kalau nanti penyimpanan diganti
     database nyata, cukup ubah fungsi ini satu tempat.
"""

from app.domain.library import Perpustakaan
from app.settings import settings

# Satu objek Perpustakaan dipakai bersama oleh semua request API
perpustakaan = Perpustakaan()


def get_perpus() -> Perpustakaan:
    """Menyuntikkan objek Perpustakaan ke endpoint (dependency injection)."""
    return perpustakaan


def siapkan_data_awal() -> None:
    """Mengisi data contoh saat aplikasi pertama kali dijalankan
    (bila tidak dimatikan lewat env var ISI_DATA_CONTOH=false)."""
    if settings.isi_data_contoh:
        perpustakaan.isi_data_contoh()
