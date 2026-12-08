"""Agenda kuliah dan tugas untuk satu mahasiswa. Jalankan: python agenda_maba.py"""
from abc import ABC, abstractmethod
from datetime import date, datetime

HARI = ("Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu")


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

    def tambah_jadwal(self, baru):
        for lama in self.jadwal:
            if baru.bentrok(lama):
                raise ValueError(f"Bentrok dengan {lama.ringkasan()}")
        self.jadwal.append(baru)
        self.jadwal.sort(key=lambda j: (HARI.index(j.hari), j.mulai))

    def tambah_tugas(self, baru):
        self.tugas.append(baru)
        self.tugas.sort(key=lambda t: t.tenggat)


def tampilkan(daftar):
    if not daftar:
        print("Belum ada data.")
    for nomor, item in enumerate(daftar, start=1):
        print(f"{nomor}. {item.ringkasan()}")


def baca_waktu(label, format_waktu):
    teks = input(label).strip()
    try:
        return datetime.strptime(teks, format_waktu)
    except ValueError:
        raise ValueError("Periksa format dan nilai tanggal atau jam.") from None


def main():
    agenda = Agenda()
    print("AGENDA MAHASISWA BARU")
    print("Data tersimpan selama program terbuka.")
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
                mulai = baca_waktu("Jam mulai (HH:MM): ", "%H:%M").time()
                akhir = baca_waktu("Jam selesai (HH:MM): ", "%H:%M").time()
                ruang = input("Ruang: ")
                agenda.tambah_jadwal(JadwalKuliah(mk, hari, mulai, akhir, ruang))
                print("Jadwal tersimpan.")
            elif pilihan == "2":
                tampilkan(agenda.jadwal)
            elif pilihan == "3":
                mk = input("Mata kuliah: ")
                judul = input("Judul tugas: ")
                tenggat = baca_waktu("Tenggat (YYYY-MM-DD): ", "%Y-%m-%d").date()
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
                    agenda.tugas[int(teks) - 1].tandai_selesai()
                    print("Tugas ditandai selesai.")
            else:
                print("Pilih nomor menu yang tersedia.")
        except ValueError as masalah:
            print(masalah)


if __name__ == "__main__":
    main()

