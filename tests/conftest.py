"""
Fixture pytest yang dipakai bersama seluruh file tes.
"""

import pytest
from fastapi.testclient import TestClient

from app import database
from app.domain.library import Perpustakaan
from app.main import app


@pytest.fixture()
def perpus_baru() -> Perpustakaan:
    """Instance Perpustakaan BARU berisi data contoh (untuk tes domain)."""
    p = Perpustakaan()
    p.isi_data_contoh()
    return p


@pytest.fixture()
def klien() -> TestClient:
    """Client HTTP untuk menguji endpoint API.

    Sebelum tiap tes, state aplikasi diganti instance BARU,
    sehingga setiap tes saling terisolasi (perubahan pada satu
    tes tidak mengotori tes berikutnya).
    """
    database.perpustakaan = Perpustakaan()
    database.perpustakaan.isi_data_contoh()
    with TestClient(app) as c:
        yield c
