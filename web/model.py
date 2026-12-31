"""Penyimpanan SQLite per akun menggunakan aturan kelas proyek PBO."""
from datetime import date

from agenda_maba import JadwalKuliah, Tugas, parse_jam


class AgendaWeb:
    """Satu objek agenda selalu terikat ke pemilik yang sedang masuk."""
    def __init__(self, db, pemilik):
        self.db, self.pemilik = db, pemilik

    def daftar(self, jenis):
        return [dict(r) for r in self.db.execute(
            f"SELECT * FROM {jenis} WHERE pemilik = ? ORDER BY id", (self.pemilik,)
        )]

    def ubah(self, jenis, nomor, data):
        # Ambil kunci tulis sebelum membaca jadwal agar dua tab tidak lolos bersamaan.
        self.db.execute("BEGIN IMMEDIATE")
        if nomor is not None:
            lama = self.db.execute(f"SELECT * FROM {jenis} WHERE pemilik=? AND id=?",
                                   (self.pemilik, nomor)).fetchone()
            if not lama:
                raise ValueError("Data sudah tidak tersedia. Muat ulang halaman.")
            if data is None:
                self.db.execute(f"DELETE FROM {jenis} WHERE pemilik=? AND id=?", (self.pemilik, nomor))
                return
            if jenis == "tugas" and set(data) == {"selesai"}:
                if not isinstance(data["selesai"], bool):
                    raise ValueError("Status tidak valid.")
                self.db.execute("UPDATE tugas SET selesai=? WHERE pemilik=? AND id=?",
                                (data["selesai"], self.pemilik, nomor))
                return

        def isi(kunci, batas=80):
            nilai = data.get(kunci, "")
            if not isinstance(nilai, str) or len(nilai.strip()) > batas:
                raise ValueError(f"Periksa {kunci}, maksimal {batas} karakter.")
            return nilai.strip()

        mk = isi("mk")
        if jenis == "jadwal":
            baru = JadwalKuliah(mk, isi("hari"), parse_jam(isi("mulai")), parse_jam(isi("akhir")), isi("ruang", 45))
            for r in self.daftar("jadwal"):
                if r["id"] == nomor or r["hari"] != baru.hari:
                    continue
                lain = JadwalKuliah(r["mk"], r["hari"], parse_jam(r["mulai"]), parse_jam(r["akhir"]), r["ruang"])
                if baru.bentrok(lain):
                    raise ValueError(f"Bentrok dengan {lain.mata_kuliah} ({lain.mulai:%H:%M}–{lain.akhir:%H:%M}). Pilih jam lain.")
            kolom = ("mk","hari","mulai","akhir","ruang")
            nilai = (mk, baru.hari, isi("mulai"), isi("akhir"), baru.ruang)
        else:
            try:
                tenggat = date.fromisoformat(isi("tenggat"))
                if tenggat.isoformat() != isi("tenggat"):
                    raise ValueError()
            except ValueError:
                raise ValueError("Pilih tanggal tenggat yang valid.") from None
            tugas = Tugas(mk, isi("judul", 110), tenggat)
            kolom = ("mk","judul","tenggat")
            nilai = (mk, tugas.judul, tugas.tenggat.isoformat())
        if nomor is None:
            params = ",".join("?" for _ in kolom)
            self.db.execute(f"INSERT INTO {jenis} (pemilik,{','.join(kolom)}) VALUES (?,{params})",
                            (self.pemilik, *nilai))
        else:
            perubahan = ",".join(k+"=?" for k in kolom)
            self.db.execute(f"UPDATE {jenis} SET {perubahan} WHERE pemilik=? AND id=?",
                            (*nilai, self.pemilik, nomor))
