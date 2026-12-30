"""Uji validasi jam dan penyimpanan dengan data sementara."""
import json
import unittest
from datetime import time, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from agenda_maba import Agenda, JadwalKuliah, KesalahanData, parse_jam


class UjiJam(unittest.TestCase):
    def test_jam_valid(self):
        for teks, hasil in (("00:00", time(0)), (" 08:05 ", time(8, 5)), ("23:59", time(23, 59))):
            with self.subTest(teks=teks):
                self.assertEqual(parse_jam(teks), hasil)

    def test_jam_tidak_valid(self):
        for teks in ("", "8:5", "8:05", "08:5", "0805", "08.05", "24:00", "12:60",
                     "08:05:00", "08:05Z", "08:05+07:00"):
            with self.subTest(teks=teks), self.assertRaisesRegex(ValueError, "HH:MM"):
                parse_jam(teks)

    def test_jam_dengan_zona_ditolak_sebelum_dibandingkan(self):
        with self.assertRaisesRegex(ValueError, "zona waktu"):
            JadwalKuliah("PBO", "Rabu", time(8), time(9, tzinfo=timezone.utc), "A-201")


class UjiBerkasAgenda(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.lokasi = Path(folder.name) / "agenda.json"
        agenda = Agenda.buka(self.lokasi)
        agenda.tambah_jadwal(JadwalKuliah("PBO", "Rabu", time(8), time(9, 40), "A-201"))

    def test_jadwal_lokal_bisa_dibuka_dan_dilanjutkan(self):
        agenda = Agenda.buka(self.lokasi)
        self.assertEqual(agenda.jadwal[0].akhir, time(9, 40))
        agenda.tambah_jadwal(JadwalKuliah("Kalkulus", "Rabu", time(9, 40), time(10, 30), "B-101"))
        self.assertEqual(len(Agenda.buka(self.lokasi).jadwal), 2)

    def test_json_dengan_zona_waktu_ditolak_tanpa_ditimpa(self):
        data = json.loads(self.lokasi.read_bytes())
        for mulai, akhir in (("08:00+07:00", "09:40+07:00"), ("08:00Z", "09:40"),
                             ("08:00", "09:40+07:00")):
            with self.subTest(mulai=mulai, akhir=akhir):
                data["jadwal"][0].update(mulai=mulai, akhir=akhir)
                awal = json.dumps(data).encode("utf-8")
                self.lokasi.write_bytes(awal)
                with self.assertRaisesRegex(KesalahanData, "zona waktu"):
                    Agenda.buka(self.lokasi)
                self.assertEqual(self.lokasi.read_bytes(), awal)


if __name__ == "__main__":
    unittest.main()
