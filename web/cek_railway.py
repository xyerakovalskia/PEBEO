"""Uji konfigurasi hosting secara terpisah. Jalankan python -m web.cek_railway."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from web.app import create_app


class UjiRailway(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.volume = Path(temp.name)
        env = patch.dict(os.environ, {
            "RAILWAY_SERVICE_ID": "uji",
            "RAILWAY_VOLUME_MOUNT_PATH": str(self.volume),
        })
        env.start()
        self.addCleanup(env.stop)

    def test_wajib_volume(self):
        for lokasi in ("", str(self.volume / "belum-dipasang")):
            with self.subTest(lokasi=lokasi), patch.dict(os.environ, RAILWAY_VOLUME_MOUNT_PATH=lokasi):
                with self.assertRaisesRegex(RuntimeError, "Railway Volume"):
                    create_app()

    def test_mulai_ulang_dengan_volume_yang_sama(self):
        def kirim(client, aksi, **isi):
            r = client.post("/api/" + aksi, json=isi, headers={"X-Agenda": "1"},
                            base_url="https://localhost")
            self.assertEqual(r.status_code, 200, r.get_data(as_text=True))
            return r

        awal = create_app().test_client()
        akun = dict(pengguna="akun_uji", sandi="contoh-uji")
        r = kirim(awal, "daftar", nama="Uji", ulang=akun["sandi"], **akun)
        self.assertIn("Secure", r.headers["Set-Cookie"])
        kirim(awal, "jadwal", mk="PBO", hari="Rabu", mulai="08:00", akhir="09:40", ruang="A-201")
        agenda = kirim(awal, "tugas", mk="PBO", judul="Laporan", tenggat="2027-01-12").get_json()
        kunci = (self.volume / "secret.key").read_bytes()

        baru = create_app().test_client()
        self.assertEqual(kunci, (self.volume / "secret.key").read_bytes())
        self.assertEqual(kirim(baru, "masuk", **akun).get_json(), agenda)

    def test_healthcheck_mendeteksi_database_hilang(self):
        client = create_app().test_client()
        self.assertEqual(client.get("/healthz").get_json(), {"status": "ok"})
        db = self.volume / "agenda.sqlite3"
        db.rename(self.volume / "salinan.sqlite3")
        self.assertEqual(client.get("/healthz").status_code, 503)
        with self.assertRaisesRegex(RuntimeError, "pulihkan cadangan"):
            create_app()
        self.assertFalse(db.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
