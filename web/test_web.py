"""Uji API tanpa menggunakan database agenda pengguna."""
import sqlite3
import tempfile
import unittest
from pathlib import Path

from web.app import create_app


class UjiAgendaWeb(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.app = create_app(self.root)
        self.app.testing = True
        self.client = self.app.test_client()
        self.user = dict(nama="Dina", pengguna="dina", sandi="tes-agenda", ulang="tes-agenda")
        self.jadwal = dict(mk="PBO", hari="Rabu", mulai="08:00", akhir="09:40", ruang="A-201")
        self.tugas = dict(mk="PBO", judul="Laporan", tenggat="2026-12-16")

    def api(self, path, data=None, code=200, method="POST"):
        r = self.client.open("/api/" + path, method=method, json=data or {}, headers={"X-Agenda":"1"})
        self.assertEqual(r.status_code, code, r.get_data(as_text=True))
        return r.get_json()

    def test_akun(self):
        self.api("daftar", dict(self.user, ulang="berbeda"), 400)
        self.api("daftar", dict(self.user, pengguna=""), 400)
        self.assertEqual(self.api("daftar",self.user)["jadwal"], [])
        self.api("keluar")
        self.api("daftar", dict(self.user, pengguna="DINA"), 400)
        self.api("masuk", dict(self.user, sandi="cobasalah"), 400)
        self.assertEqual(self.api("masuk",self.user)["nama"], "Dina")
        with sqlite3.connect(self.root / "agenda.sqlite3") as db:
            self.assertNotEqual(db.execute("SELECT sandi FROM akun").fetchone()[0], self.user["sandi"])
        db.close()

    def test_isolasi(self):
        self.api("daftar",self.user)
        tid = self.api("tugas",self.tugas)["tugas"][0]["id"]
        jid = self.api("jadwal",self.jadwal)["jadwal"][0]["id"]
        self.client = self.app.test_client()
        self.api("daftar",dict(self.user,pengguna="rini"))
        self.assertEqual(self.api("agenda")["tugas"], [])
        self.api(f"tugas/{tid}", {"selesai":True},400,"PUT")
        self.api(f"jadwal/{jid}", None,400,"DELETE")
        self.assertEqual(len(self.api("jadwal",self.jadwal)["jadwal"]),1)

    def test_bentrok_dan_edit(self):
        self.api("daftar", self.user)
        nomor = self.api("jadwal",self.jadwal)["jadwal"][0]["id"]
        self.api("jadwal",dict(self.jadwal,mulai="8:5"),400)
        self.api("jadwal",dict(self.jadwal,mulai="10:00"),400)
        self.api("jadwal",dict(self.jadwal,mk="Kalkulus",mulai="09:00",akhir="10:30"),400)
        self.api("jadwal",dict(self.jadwal,mk="Kalkulus",mulai="09:40",akhir="10:30"))
        self.api(f"jadwal/{nomor}",dict(self.jadwal,akhir="09:45"),400,"PUT")
        self.api(f"jadwal/{nomor}",dict(self.jadwal,ruang="Lab"),200,"PUT")
        self.assertEqual(self.api("agenda")["jadwal"][0]["ruang"], "Lab")
        self.assertEqual(len(self.api(f"jadwal/{nomor}",method="DELETE")["jadwal"]),1)

    def test_tugas_dan_penyimpanan(self):
        self.api("daftar", self.user)
        self.api("tugas",dict(self.tugas,tenggat="2026-02-30"),400)
        nomor = self.api("tugas", self.tugas)["tugas"][0]["id"]
        self.api(f"tugas/{nomor}",{"selesai":True},method="PUT")
        self.api(f"tugas/{nomor}", dict(self.tugas,judul="Laporan akhir"),method="PUT")
        self.api("keluar")
        self.client = create_app(self.root).test_client()
        t = self.api("masuk",self.user)["tugas"][0]
        self.assertEqual((t["judul"],t["selesai"]),("Laporan akhir",1))
        self.api(f"tugas/{nomor}",{"selesai":False},method="PUT")
        self.assertEqual(self.api(f"tugas/{nomor}",method="DELETE")["tugas"],[])

    def test_halaman_masuk_dan_keluar(self):
        halaman = self.client.get("/").get_data(as_text=True)
        self.assertIn('id="auth"', halaman)
        self.assertIn("Buat akun", halaman)
        self.assertNotIn('id="nav"', halaman)
        self.api("agenda", code=401)
        with sqlite3.connect(self.root / "agenda.sqlite3") as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM akun").fetchone()[0], 0)
        db.close()
        self.api("daftar", self.user)
        self.assertIn('id="nav"', self.client.get("/").get_data(as_text=True))
        self.api("keluar")
        self.assertIn('id="auth"', self.client.get("/").get_data(as_text=True))
        self.api("agenda", code=401)
        self.api("tugas", self.tugas, 401)

    def test_sesi_tamu_lama_ditolak(self):
        with sqlite3.connect(self.root / "agenda.sqlite3") as db:
            uid = db.execute("INSERT INTO akun(nama) VALUES ('Tamu lama')").lastrowid
        db.close()
        with self.client.session_transaction() as sesi:
            sesi["uid"] = sesi["demo"] = uid
        self.api("agenda", code=401)
        with self.client.session_transaction() as sesi:
            self.assertFalse(sesi)
        self.assertIn('id="auth"', self.client.get("/").get_data(as_text=True))

    def test_permintaan_tanpa_sesi(self):
        self.api("agenda", code=401)
        self.api("jadwal",self.jadwal,401)
        self.api("tugas/1", {"selesai":True}, 401, "PUT")
        self.api("jadwal/1", None, 401, "DELETE")
        self.assertEqual(self.client.post("/api/agenda",json={}).status_code,403)


if __name__ == "__main__":
    unittest.main()
