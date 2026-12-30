"""Agenda kuliah dan tugas untuk satu mahasiswa. Jalankan: python agenda_maba.py"""
import json
import os
from abc import ABC, abstractmethod
from datetime import date, datetime, time
from pathlib import Path
from tempfile import NamedTemporaryFile

HARI = ("Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu")
BERKAS_AGENDA = Path(__file__).resolve().parent / "data_agenda" / "agenda.json"


class KesalahanData(Exception):
    """Agenda tidak dapat dibaca atau disimpan dengan aman."""


def parse_jam(teks):
    """Baca jam lokal dalam format HH:MM yang sama di desktop dan terminal."""
    teks = teks.strip()
    try:
        jam = time.fromisoformat(teks)
    except ValueError:
        jam = None
    if jam is None or jam.tzinfo is not None or jam.isoformat(timespec="minutes") != teks:
        raise ValueError("Gunakan format HH:MM dari 00:00 sampai 23:59, misalnya 08:05.")
    return jam


def baca_berkas(lokasi):
    try:
        return lokasi.read_bytes()
    except FileNotFoundError:
        return None


def tulis_berkas(lokasi, sebelumnya, isi):
    # Kunci dilepas oleh sistem operasi ketika berkas ditutup, termasuk saat program berhenti.
    lokasi.parent.mkdir(parents=True, exist_ok=True)
    with lokasi.with_suffix(".lock").open("a+b") as kunci:
        if os.name == "nt":
            import msvcrt
            kunci.seek(0)
            msvcrt.locking(kunci.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(kunci, fcntl.LOCK_EX)

        if baca_berkas(lokasi) != sebelumnya:
            raise KesalahanData("Data berubah di luar aplikasi. Buka ulang agenda sebelum mencoba lagi.")

        # Ganti berkas lama hanya setelah seluruh data baru selesai ditulis.
        sementara = NamedTemporaryFile(dir=lokasi.parent, delete=False)
        try:
            with sementara:
                sementara.write(isi)
                sementara.flush()
                os.fsync(sementara.fileno())
            os.replace(sementara.name, lokasi)
        except OSError:
            Path(sementara.name).unlink(missing_ok=True)
            raise


class Kegiatan(ABC):
    def __init__(self, mata_kuliah):
        if not mata_kuliah.strip():
            raise ValueError("Nama mata kuliah wajib diisi.")
        self.mata_kuliah = mata_kuliah.strip()

    @abstractmethod
    def ringkasan(self):
        """Kembalikan satu baris informasi untuk ditampilkan di agenda."""


class JadwalKuliah(Kegiatan):
    def __init__(self, mata_kuliah, hari, mulai, akhir, ruang):
        super().__init__(mata_kuliah)
        if hari not in HARI:
            raise ValueError("Gunakan nama hari, misalnya Senin.")
        if mulai.tzinfo is not None or akhir.tzinfo is not None:
            raise ValueError("Jam kuliah harus berupa waktu lokal tanpa zona waktu, misalnya 08:05.")
        if mulai >= akhir:
            raise ValueError("Jam selesai harus sesudah jam mulai.")
        if not ruang.strip():
            raise ValueError("Ruang wajib diisi.")
        self.hari = hari
        self.mulai = mulai
        self.akhir = akhir
        self.ruang = ruang.strip()

    def bentrok(self, lain):
        return (self.hari == lain.hari and self.mulai < lain.akhir
                and lain.mulai < self.akhir)

    def ringkasan(self):
        return (f"{self.hari} {self.mulai:%H:%M}-{self.akhir:%H:%M}"
                f" | {self.mata_kuliah} | {self.ruang}")


class Tugas(Kegiatan):
    def __init__(self, mata_kuliah, judul, tenggat):
        super().__init__(mata_kuliah)
        if not judul.strip():
            raise ValueError("Judul tugas wajib diisi.")
        self.judul = judul.strip()
        self.tenggat = tenggat
        self.__selesai = False

    def tandai_selesai(self):
        if self.__selesai:
            raise ValueError("Tugas sudah selesai.")
        self.__selesai = True

    def status(self):
        if self.__selesai:
            return "Selesai"
        if self.tenggat < date.today():
            return "Terlambat"
        return "Terbuka"

    def ringkasan(self):
        return f"{self.tenggat} | {self.mata_kuliah} | {self.judul} | {self.status()}"


class Agenda:
    def __init__(self):
        self.jadwal = []
        self.tugas = []
        self._lokasi = None
        self._isi_terakhir = None

    @classmethod
    def buka(cls, lokasi=BERKAS_AGENDA):
        agenda = cls()
        lokasi = Path(lokasi)
        try:
            isi = baca_berkas(lokasi)
            if isi is not None:
                data = json.loads(isi)
                if not isinstance(data["jadwal"], list) or not isinstance(data["tugas"], list):
                    raise ValueError("Format daftar tidak valid.")
                for j in data["jadwal"]:
                    agenda.tambah_jadwal(JadwalKuliah(
                        j["mata_kuliah"], j["hari"], time.fromisoformat(j["mulai"]),
                        time.fromisoformat(j["akhir"]), j["ruang"]
                    ))
                for t in data["tugas"]:
                    tugas = Tugas(t["mata_kuliah"], t["judul"], date.fromisoformat(t["tenggat"]))
                    if not isinstance(t["selesai"], bool):
                        raise ValueError("Status tugas tidak valid.")
                    if t["selesai"]:
                        tugas.tandai_selesai()
                    agenda.tambah_tugas(tugas)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as masalah:
            raise KesalahanData(f"Gagal membaca agenda di {lokasi}. Periksa berkas tersebut.\n{masalah}") from masalah

        # Aktifkan penyimpanan setelah seluruh data berhasil dimuat.
        agenda._lokasi = lokasi
        agenda._isi_terakhir = isi
        return agenda

    def _simpan(self, jadwal, tugas, selesai=None):
        if self._lokasi is None:
            return
        data = {
            "jadwal": [
                {"mata_kuliah": j.mata_kuliah, "hari": j.hari, "mulai": j.mulai.isoformat(),
                 "akhir": j.akhir.isoformat(), "ruang": j.ruang}
                for j in jadwal
            ],
            "tugas": [
                {"mata_kuliah": t.mata_kuliah, "judul": t.judul, "tenggat": t.tenggat.isoformat(),
                 "selesai": t is selesai or t.status() == "Selesai"}
                for t in tugas
            ],
        }
        isi = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        try:
            tulis_berkas(self._lokasi, self._isi_terakhir, isi)
        except OSError as masalah:
            raise KesalahanData(f"Gagal menyimpan agenda. Periksa akses ke {self._lokasi}.\n{masalah}") from masalah
        self._isi_terakhir = isi

    def tambah_jadwal(self, baru):
        for lama in self.jadwal:
            if baru.bentrok(lama):
                raise ValueError(f"Bentrok dengan {lama.ringkasan()}")
        jadwal = sorted([*self.jadwal, baru], key=lambda j: (HARI.index(j.hari), j.mulai))
        self._simpan(jadwal, self.tugas)
        self.jadwal[:] = jadwal

    def tambah_tugas(self, baru):
        tugas = sorted([*self.tugas, baru], key=lambda t: t.tenggat)
        self._simpan(self.jadwal, tugas)
        self.tugas[:] = tugas

    def selesaikan(self, tugas):
        if tugas not in self.tugas:
            raise ValueError("Tugas tidak ada dalam agenda.")
        if tugas.status() == "Selesai":
            raise ValueError("Tugas sudah selesai.")
        self._simpan(self.jadwal, self.tugas, selesai=tugas)
        tugas.tandai_selesai()


def tampilkan(daftar):
    if not daftar:
        print("Belum ada data.")
    for nomor, item in enumerate(daftar, start=1):
        print(f"{nomor}. {item.ringkasan()}")


def baca_tenggat():
    teks = input("Tenggat (YYYY-MM-DD): ").strip()
    try:
        return datetime.strptime(teks, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Periksa tanggal tenggat dan gunakan format YYYY-MM-DD.") from None


def main():
    try:
        agenda = Agenda.buka()
    except KesalahanData as masalah:
        print(masalah)
        return
    print("AGENDA MAHASISWA BARU")
    print(f"Data tersimpan otomatis di {BERKAS_AGENDA}")
    while True:
        print("\n1 Tambah jadwal  |  2 Lihat jadwal  |  3 Tambah tugas")
        print("4 Lihat tugas    |  5 Tandai selesai |  0 Keluar")
        pilihan = input("Pilih menu: ").strip()
        try:
            if pilihan == "0":
                break
            elif pilihan == "1":
                mk = input("Mata kuliah: ")
                hari = input("Hari: ").strip().capitalize()
                mulai = parse_jam(input("Jam mulai (HH:MM): "))
                akhir = parse_jam(input("Jam selesai (HH:MM): "))
                ruang = input("Ruang: ")
                agenda.tambah_jadwal(JadwalKuliah(mk, hari, mulai, akhir, ruang))
                print("Jadwal tersimpan.")
            elif pilihan == "2":
                tampilkan(agenda.jadwal)
            elif pilihan == "3":
                mk = input("Mata kuliah: ")
                judul = input("Judul tugas: ")
                tenggat = baca_tenggat()
                agenda.tambah_tugas(Tugas(mk, judul, tenggat))
                print("Tugas tersimpan.")
            elif pilihan == "4":
                tampilkan(agenda.tugas)
            elif pilihan == "5":
                tampilkan(agenda.tugas)
                if agenda.tugas:
                    teks = input("Nomor tugas pada daftar: ").strip()
                    if not teks.isdecimal() or not 1 <= int(teks) <= len(agenda.tugas):
                        raise ValueError("Pilih nomor tugas yang ada di daftar.")
                    agenda.selesaikan(agenda.tugas[int(teks) - 1])
                    print("Tugas ditandai selesai.")
            else:
                print("Pilih nomor menu yang tersedia.")
        except (ValueError, KesalahanData) as masalah:
            print(masalah)


if __name__ == "__main__":
    main()

