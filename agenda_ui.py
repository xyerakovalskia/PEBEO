"""Tampilan desktop Agenda Maba. Jalankan dengan python agenda_ui.py."""

import calendar
import tkinter as tk
from datetime import date, datetime
from tkinter import messagebox, ttk

from agenda_maba import Agenda, HARI, JadwalKuliah, KesalahanData, Tugas


BULAN = ("", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
         "Juli", "Agustus", "September", "Oktober", "November", "Desember")
HARI_PENDEK = tuple(hari[:3] for hari in HARI)
PILIHAN_JAM = [f"{jam:02}:{menit:02}" for jam in range(24) for menit in range(0, 60, 10)]
LATAR = "#f3f6f7"
PUTIH = "#ffffff"
TEKS = "#192f39"
REDUP = "#566d77"
GARIS = "#dde6e9"
HIJAU = "#08786d"
GELAP = "#075c56"
MINT = "#e0f4ed"
MERAH = "#b33632"


def font(ukuran=11, tebal=False):
    return ("Segoe UI", -ukuran, "bold" if tebal else "normal")


def label(induk, teks, ukuran=14, warna=TEKS, tebal=False, **opsi):
    return tk.Label(induk, text=teks, font=font(ukuran, tebal), fg=warna,
                    bg=induk["bg"], bd=0, padx=0, pady=0, **opsi)


def tombol(induk, teks, aksi, utama=False, **opsi):
    latar = HIJAU if utama else induk["bg"]
    sorot = GELAP if utama else MINT
    btn = tk.Button(induk, text=teks, command=aksi, bg=latar,
                    fg=PUTIH if utama else GELAP, activebackground=sorot,
                    activeforeground=PUTIH if utama else GELAP, bd=0,
                    relief="flat", cursor="hand2", font=font(14, True), **opsi)
    btn.bind("<Enter>", lambda e: btn.configure(bg=sorot))
    btn.bind("<Leave>", lambda e: btn.configure(bg=latar))
    btn.bind("<Return>", lambda e: btn.invoke())
    return btn


def kotak(kanvas, x, y, kanan, bawah, radius, warna):
    """Persegi bersudut bulat untuk latar ilustrasi."""
    r = radius
    kanvas.create_polygon(x+r, y, kanan-r, y, kanan, y, kanan, y+r,
                          kanan, bawah-r, kanan, bawah, kanan-r, bawah,
                          x+r, bawah, x, bawah, x, bawah-r, x, y+r, x, y,
                          smooth=True, splinesteps=20, fill=warna, outline="")


def logo(induk):
    k = tk.Canvas(induk, width=38, height=38, bg=PUTIH, highlightthickness=0)
    kotak(k, 0, 0, 38, 38, 10, HIJAU)
    k.create_polygon(7, 10, 13, 10, 18, 13, 18, 29, 13, 26, 7, 26, fill=PUTIH)
    k.create_polygon(20, 13, 25, 10, 31, 10, 31, 26, 25, 26, 20, 29, fill="#a2e8ce")
    k.create_polygon(25, 7, 28, 7, 28, 18, 26, 16, 25, 18, fill="#ffcf70")
    return k


def gambar_kampus(k, lebar):
    """Ilustrasi gedung dan menara jam di sisi kanan ringkasan."""
    x = lebar - 390
    k.create_oval(x+221, 12, x+330, 121, fill="#ffd17a", outline="")
    for posisi, tinggi in [(23, 40), (310, 25), (90, 18)]:
        a = x + posisi
        k.create_line(a, tinggi, a+40, tinggi, width=3, fill="#80c7b8", capstyle="round")
        k.create_line(a+14, tinggi-5, a+31, tinggi-5, width=3, fill="#80c7b8", capstyle="round")
    for a, b in [(85, 52), (103, 42), (275, 39)]:
        k.create_line(x+a, b, x+a+5, b+3, x+a+10, b-1, fill="#113f43", width=2)
    k.create_polygon(x-50, 140, x+20, 80, x+115, 116, x+230, 65,
                     x+330, 88, lebar, 55, lebar, 140, fill="#267a70")
    for a, tinggi in [(25, 61), (45, 43), (333, 76), (355, 51)]:
        k.create_oval(x+a-12, 135-tinggi, x+a+12, 132, fill="#5db59b", outline="")
        k.create_line(x+a, 150-tinggi, x+a, 140, fill="#125450", width=3)
    for a in [65, 211]:
        k.create_rectangle(x+a, 78, x+a+96, 140, fill="#f8e3ba", outline="")
        k.create_polygon(x+a-6, 80, x+a+6, 65, x+a+94, 65, x+a+99, 80, fill="#cb7545")
        for j in range(5):
            for y in [87, 109]:
                kiri = x+a+8+17*j
                k.create_rectangle(kiri, y, kiri+9, y+14, fill="#316064", outline="")
    k.create_rectangle(x+162, 37, x+210, 95, fill="#ffefcf", outline="")
    k.create_polygon(x+154, 39, x+186, 12, x+218, 39, fill="#e49355")
    k.create_oval(x+174, 43, x+198, 67, outline=GELAP, fill=PUTIH, width=2)
    k.create_line(x+186, 47, x+186, 55, x+192, 58, fill=GELAP, width=2)
    k.create_rectangle(x+135, 88, x+237, 140, fill="#285459", outline="")
    k.create_polygon(x+125, 89, x+186, 62, x+247, 89, fill="#fff0cf")
    k.create_polygon(x+144, 85, x+186, 68, x+228, 85, fill="#e6b57e")
    for a in [136, 156, 205, 225]:
        k.create_rectangle(x+a, 89, x+a+10, 132, fill="#fff0cf", outline="")
    for j in range(3):
        k.create_rectangle(x+131-5*j, 129+4*j, x+241+5*j, 133+4*j,
                           fill=("#ffedc9", "#e4bd87", "#ffedc9")[j], outline="")
    for a, r in [(6, 18), (40, 23), (65, 15), (85, 12), (292, 14), (310, 20), (344, 24), (374, 17)]:
        k.create_oval(x+a-r, 144-r, x+a+r, 144+r, fill="#0c4949", outline="")


def ilustrasi_kosong(induk, jadwal):
    k = tk.Canvas(induk, width=134, height=104, bg=PUTIH, highlightthickness=0)
    k.create_oval(22, 6, 114, 98, fill="#eef8f4" if jadwal else "#fff6e4", outline="")
    for x, y, r in [(16, 42, 3), (106, 12, 3), (121, 68, 2)]:
        k.create_oval(x-r, y-r, x+r, y+r, fill="#e8b154", outline="")
    if jadwal:
        kotak(k, 29, 28, 102, 85, 8, "#9fd1c5")
        kotak(k, 33, 24, 106, 81, 8, HIJAU)
        k.create_rectangle(35, 40, 104, 77, fill=PUTIH, outline="")
        for x in [49, 90]:
            k.create_line(x, 20, x, 30, width=4, fill=GELAP, capstyle="round")
        for y in (47, 63):
            for x in (43, 59, 75, 91):
                kotak(k, x, y, x+8, y+8, 2, "#f4b24b" if (x,y)==(75,63) else "#baded5")
    else:
        kotak(k, 38, 20, 95, 88, 7, "#edcb8f")
        kotak(k, 42, 17, 99, 85, 7, "#d79438")
        kotak(k, 44, 19, 97, 83, 6, PUTIH)
        kotak(k, 57, 13, 84, 25, 4, "#efb24e")
        for y in [35, 50, 65]:
            k.create_line(51, y+2, 54, y+5, 60, y-2, width=2, fill=HIJAU)
            k.create_line(66, y+2, 87, y+2, width=3, fill="#e2d2b8")
        k.create_oval(81, 61, 111, 91, fill=HIJAU, outline="")
        k.create_line(89, 76, 94, 81, 103, 71, fill=PUTIH, width=3)
    return k


class Kalender(tk.Frame):
    def __init__(self, induk):
        super().__init__(induk, bg=PUTIH)
        self.pilihan = date.today()
        self.bulan = self.pilihan.replace(day=1)
        self.judul = label(self, "", 15, tebal=True)
        self.judul.grid(row=0, column=1, columnspan=5)
        for kolom, arah, ikon in [(0, -1, "‹"), (6, 1, "›")]:
            tombol(self, ikon, lambda a=arah: self.geser(a), padx=9).grid(row=0, column=kolom)
        for i, hari in enumerate(HARI_PENDEK):
            self.columnconfigure(i, weight=1, uniform="hari")
            label(self, hari, 12, REDUP, True).grid(row=1, column=i, pady=4)
        self.hari = []
        for i in range(42):
            btn = tk.Button(self, relief="flat", bd=0, font=font(14), cursor="hand2",
                            activebackground=MINT, activeforeground=GELAP,
                            command=lambda n=i: self.pilih(n))
            btn.grid(row=2+i//7, column=i%7, sticky="ew", padx=2, pady=1)
            self.hari.append(btn)
        self.tampilkan()

    def geser(self, arah):
        tahun, indeks = divmod(self.bulan.month - 1 + arah, 12)
        if 1 <= self.bulan.year + tahun <= 9999:
            self.bulan = date(self.bulan.year + tahun, indeks+1, 1)
            self.tampilkan()

    def pilih(self, indeks):
        self.pilihan = self.bulan.replace(day=indeks - self.bulan.weekday() + 1)
        self.tampilkan()

    def tampilkan(self):
        self.judul.configure(text=f"{BULAN[self.bulan.month]} {self.bulan.year}")
        awal, jumlah = calendar.monthrange(self.bulan.year, self.bulan.month)
        for i, btn in enumerate(self.hari):
            hari = i - awal + 1
            if not 1 <= hari <= jumlah:
                btn.configure(text="", state="disabled", bg=PUTIH, cursor="")
                continue
            tanggal = self.bulan.replace(day=hari)
            aktif = tanggal == self.pilihan
            dasar = MINT if tanggal == date.today() else PUTIH
            btn.configure(text=hari, state="normal", cursor="hand2",
                          bg=HIJAU if aktif else dasar, fg=PUTIH if aktif else TEKS)


class Formulir(tk.Toplevel):
    def __init__(self, aplikasi, jadwal):
        super().__init__(aplikasi)
        self.withdraw()
        self.aplikasi = aplikasi
        self.jadwal = jadwal
        judul = "Tambah jadwal" if jadwal else "Tambah tugas"
        self.title(judul)
        self.configure(bg=PUTIH)
        self.resizable(False, False)
        self.transient(aplikasi)
        isi = tk.Frame(self, bg=PUTIH, padx=26, pady=21)
        isi.pack(fill="both", expand=True)
        label(isi, judul, 22, tebal=True).pack(anchor="w")
        self.mk = self.isian(isi, "Mata kuliah")
        if jadwal:
            hari = aplikasi.hari.get()
            self.hari = self.isian(isi, "Hari", HARI, hari if hari in HARI else aplikasi.hari_ini())
            self.hari.configure(state="readonly")
            waktu = tk.Frame(isi, bg=PUTIH)
            waktu.pack(fill="x")
            for i in range(2):
                waktu.columnconfigure(i, weight=1, uniform="jam")
            kiri, kanan = tk.Frame(waktu, bg=PUTIH), tk.Frame(waktu, bg=PUTIH)
            kiri.grid(row=0, column=0, sticky="ew", padx=(0, 7))
            kanan.grid(row=0, column=1, sticky="ew", padx=(7, 0))
            self.mulai = self.isian(kiri, "Jam mulai", PILIHAN_JAM, "08:00")
            self.akhir = self.isian(kanan, "Jam selesai", PILIHAN_JAM, "09:40")
            label(isi, "Pilih atau ketik jam dalam format 24 jam (HH:MM).", 13, REDUP).pack(anchor="w", pady=(6, 0))
            self.ruang = self.isian(isi, "Ruang")
        else:
            self.judul = self.isian(isi, "Judul tugas")
            label(isi, "Tanggal tenggat", 14, tebal=True).pack(anchor="w", pady=(14, 3))
            self.kalender = Kalender(isi)
            self.kalender.pack(fill="x")
        self.pesan = label(isi, "", 13, MERAH, wraplength=380, justify="left")
        self.pesan.pack(anchor="w", pady=7)
        self.bind("<KeyPress>", self.hapus_pesan)
        self.bind("<<ComboboxSelected>>", self.hapus_pesan)
        self.bind("<ButtonPress-1>", self.hapus_pesan)
        aksi = tk.Frame(isi, bg=PUTIH)
        aksi.pack(fill="x")
        tombol(aksi, "Simpan jadwal" if jadwal else "Simpan tugas", self.simpan,
               utama=True, padx=16, pady=7).pack(side="right")
        tombol(aksi, "Batal", self.destroy, padx=15, pady=7).pack(side="right", padx=8)
        self.bind("<Escape>", lambda e: self.destroy())
        self.update_idletasks()
        tinggi = self.winfo_reqheight()
        x = aplikasi.winfo_rootx() + (aplikasi.winfo_width() - 444)//2
        y = aplikasi.winfo_rooty() + (aplikasi.winfo_height() - tinggi)//2
        self.geometry(f"444x{tinggi}+{max(0, x)}+{max(0, y)}")
        self.deiconify()
        self.grab_set()
        self.mk.focus_set()

    def hapus_pesan(self, event):
        self.pesan.configure(text="")

    @staticmethod
    def isian(induk, nama, pilihan=None, awal=""):
        label(induk, nama, 14, tebal=True).pack(anchor="w", pady=(12, 5))
        if pilihan:
            widget = ttk.Combobox(induk, values=pilihan, width=8, font=font(15), height=9)
            widget.set(awal)
        else:
            widget = ttk.Entry(induk, font=font(15))
        widget.pack(fill="x")
        return widget

    @staticmethod
    def baca_jam(kolom):
        try:
            return datetime.strptime(kolom.get().strip(), "%H:%M").time()
        except ValueError:
            kolom.focus_set()
            raise ValueError("Gunakan jam 00:00 sampai 23:59, misalnya 08:30.") from None

    def simpan(self):
        app = self.aplikasi
        try:
            if self.jadwal:
                baru = JadwalKuliah(self.mk.get(), self.hari.get(), self.baca_jam(self.mulai),
                                    self.baca_jam(self.akhir), self.ruang.get())
                app.agenda.tambah_jadwal(baru)
                app.hari.set(baru.hari)
            else:
                if self.kalender.pilihan.replace(day=1) != self.kalender.bulan:
                    raise ValueError("Pilih tanggal tenggat pada bulan yang ditampilkan.")
                baru = Tugas(self.mk.get(), self.judul.get(), self.kalender.pilihan)
                app.agenda.tambah_tugas(baru)
                app.status.set("Aktif")
        except KesalahanData as masalah:
            messagebox.showerror("Gagal menyimpan", str(masalah), parent=self)
            return
        except ValueError as kesalahan:
            self.pesan.configure(text=str(kesalahan)[:120])
            self.update_idletasks()
            self.geometry(f"444x{self.winfo_reqheight()}")
            return
        self.destroy()
        app.perbarui()
        app.panel[self.jadwal].lihat(baru)

class Panel(tk.Frame):
    """Daftar kegiatan dengan filter dan area gulir masing-masing."""

    def __init__(self, induk, aplikasi, jadwal):
        super().__init__(induk, bg=PUTIH, highlightbackground=GARIS, highlightthickness=1)
        self.app = aplikasi
        self.jadwal = jadwal
        self.pilihan = aplikasi.hari if jadwal else aplikasi.status
        atas = tk.Frame(self, bg=PUTIH)
        atas.pack(fill="x", padx=20, pady=(18, 15))
        judul = "Jadwal kuliah" if jadwal else "Daftar tugas"
        label(atas, judul, 20, tebal=True).pack(side="left")
        tombol(atas, "＋  Jadwal" if jadwal else "＋  Tugas",
               lambda: Formulir(aplikasi, jadwal), utama=True,
               padx=12, pady=5).pack(side="right")
        bar = tk.Frame(self, bg=LATAR, padx=3, pady=3)
        bar.pack(fill="x", padx=20, pady=(0, 14))
        self.filter = {}
        nama = ("Semua", *HARI) if jadwal else ("Semua", "Aktif", "Selesai")
        for i, nilai in enumerate(nama):
            bar.columnconfigure(i, weight=1, uniform="filter")
            teks = nilai[:3] if nilai in HARI else nilai
            btn = tk.Button(bar, text=teks, font=font(13, True), bg=LATAR, bd=0, padx=0,
                            pady=5, relief="flat", cursor="hand2", activebackground=MINT,
                            activeforeground=GELAP, command=lambda n=nilai: self.pilih(n))
            btn.grid(row=0, column=i, sticky="ew")
            self.filter[nilai] = btn

        self.area = tk.Canvas(self, bg=PUTIH, highlightthickness=0, width=1, height=1)
        self.gulir = ttk.Scrollbar(self, command=self.area.yview)
        self.area.configure(yscrollcommand=self.gulir.set)
        self.area.pack(side="left", fill="both", expand=True)
        self.isi = tk.Frame(self.area, bg=PUTIH)
        self.jendela = self.area.create_window(0, 0, anchor="nw", window=self.isi)
        self.area.bind("<Configure>", self.atur_ukuran)
        self.isi.bind("<Configure>", self.atur_gulir)
        self.baris = {}

    def atur_ukuran(self, event):
        self.area.itemconfigure(self.jendela, width=event.width)
        for item in self.baris:
            self.bungkus(item)
        self.atur_gulir()

    def atur_gulir(self, event=None):
        tinggi = self.isi.winfo_reqheight()
        self.area.configure(scrollregion=(0, 0, self.area.winfo_width(), tinggi))
        if tinggi > self.area.winfo_height():
            self.gulir.pack(side="right", fill="y", before=self.area)
        else:
            self.gulir.pack_forget()

    def pilih(self, nilai):
        self.pilihan.set(nilai)
        self.tampilkan()

    def lihat(self, item):
        self.update_idletasks()
        if item in self.baris:
            y = self.baris[item][0].master.winfo_y() - 34
            self.area.yview_moveto(max(0, y) / max(1, self.isi.winfo_height()))

    def tampilkan(self):
        for widget in self.isi.winfo_children():
            widget.destroy()
        self.baris.clear()
        pilihan = self.pilihan.get()
        for nilai, btn in self.filter.items():
            aktif = nilai == pilihan
            btn.configure(bg=HIJAU if aktif else LATAR, fg=PUTIH if aktif else REDUP)
        agenda = self.app.agenda
        if self.jadwal:
            hari_lalu = None
            for jadwal in agenda.jadwal:
                if pilihan not in ("Semua", jadwal.hari):
                    continue
                if pilihan == "Semua" and jadwal.hari != hari_lalu:
                    label(self.isi, jadwal.hari, 13, HIJAU, True).pack(anchor="w", padx=22, pady=(6, 2))
                    hari_lalu = jadwal.hari
                self.baris_jadwal(jadwal)
        else:
            for tugas in agenda.tugas:
                status = "Selesai" if tugas.status() == "Selesai" else "Aktif"
                if pilihan in ("Semua", status):
                    self.baris_tugas(tugas)
        if not self.baris:
            self.kosong(pilihan)
        self.area.yview_moveto(0)

    def kosong(self, pilihan):
        if self.jadwal:
            judul = "Belum ada jadwal" if pilihan == "Semua" else f"Tidak ada kelas hari {pilihan}"
            pesan = "Tambahkan jadwal kuliah pertamamu." if not self.app.agenda.jadwal else "Pilih hari lain atau lihat semua jadwal."
        elif pilihan == "Selesai":
            judul, pesan = "Belum ada tugas selesai", "Centang tugas yang sudah kamu kerjakan."
        elif pilihan == "Aktif" and self.app.agenda.tugas:
            judul, pesan = "Semua tugas selesai", "Lihat kembali tugas di tab Selesai."
        else:
            judul, pesan = "Belum ada tugas", "Tambahkan tugas beserta tenggatnya."
        ilustrasi_kosong(self.isi, self.jadwal).pack(pady=(32, 9))
        label(self.isi, judul, 17, tebal=True).pack()
        label(self.isi, pesan, 14, REDUP).pack(pady=(5, 25))

    def buat_baris(self):
        baris = tk.Frame(self.isi, bg=PUTIH)
        baris.pack(fill="x", padx=22, pady=13)
        tk.Frame(self.isi, bg=GARIS, height=1).pack(fill="x", padx=22)
        return baris

    def baris_jadwal(self, jadwal):
        baris = self.buat_baris()
        label(baris, jadwal.mulai.strftime("%H:%M"), 16, tebal=True).grid(row=0, column=0, sticky="w")
        label(baris, jadwal.akhir.strftime("%H:%M"), 14, REDUP).grid(row=1, column=0, sticky="w")
        tk.Frame(baris, bg="#6bc5ac", width=3).grid(row=0, column=1, rowspan=2, sticky="ns", padx=17)
        mk = label(baris, jadwal.mata_kuliah, 16, tebal=True, justify="left")
        ruang = label(baris, "Ruang " + jadwal.ruang, 14, REDUP, justify="left")
        mk.grid(row=0, column=2, sticky="w")
        ruang.grid(row=1, column=2, sticky="w", pady=(3, 0))
        self.baris[jadwal] = (mk, ruang)
        self.bungkus(jadwal)

    def baris_tugas(self, tugas):
        baris = self.buat_baris()
        baris.columnconfigure(1, weight=1)
        selesai = tugas.status() == "Selesai"
        if selesai:
            cek = label(baris, "✓", 19, HIJAU, True)
        else:
            cek = tk.Button(baris, text="☐", font=("Segoe UI Symbol", -22), bg=PUTIH,
                            fg=HIJAU, bd=0, padx=0, pady=0, cursor="hand2",
                            activebackground=MINT, command=lambda: self.app.selesaikan(tugas))
        cek.grid(row=0, column=0, rowspan=2, padx=(0, 12), sticky="n")
        judul = label(baris, tugas.judul, 16, REDUP if selesai else TEKS, True, justify="left")
        mk = label(baris, tugas.mata_kuliah, 14, REDUP, justify="left")
        judul.grid(row=0, column=1, sticky="w")
        mk.grid(row=1, column=1, sticky="w", pady=(3, 0))
        tenggat = tugas.tenggat
        tanggal = f"{tenggat.day} {BULAN[tenggat.month][:3]} {tenggat.year}"
        teks = tanggal
        warna, latar = REDUP, LATAR
        hari = (tenggat - date.today()).days
        if selesai:
            teks, warna, latar = "Selesai", HIJAU, MINT
        elif hari < 0:
            teks, warna, latar = "Terlambat", MERAH, "#fce9e7"
        elif hari <= 1:
            teks = "Hari ini" if hari == 0 else "Besok"
            warna, latar = "#90580b", "#fff0ce"
        tanda = label(baris, teks, 12, warna, True)
        tanda.configure(bg=latar, padx=8, pady=3)
        tanda.grid(row=0, column=2, sticky="e")
        if selesai or hari <= 1:
            label(baris, tanggal, 12, REDUP).grid(row=1, column=2, sticky="e", pady=(3, 0))
        self.baris[tugas] = (judul, mk)
        self.bungkus(tugas)

    def bungkus(self, item):
        lebar = self.area.winfo_width() - (154 if self.jadwal else 198)
        for teks in self.baris[item]:
            teks.configure(wraplength=max(100, lebar))


class AgendaMaba(tk.Tk):
    def __init__(self):
        agenda = Agenda.buka()
        super().__init__()
        self.title("Agenda Maba")
        self.configure(bg=LATAR)
        lebar = min(1100, self.winfo_screenwidth() - 50)
        tinggi = min(760, self.winfo_screenheight() - 95)
        self.geometry(f"{lebar}x{tinggi}")
        self.minsize(890, 590)
        self.agenda = agenda
        self.tanggal = date.today()
        self.hari = tk.StringVar(value="Semua")
        self.status = tk.StringVar(value="Semua")
        gaya = ttk.Style(self)
        gaya.theme_use("clam")
        for nama in ("TEntry", "TCombobox"):
            gaya.configure(nama, padding=8, bordercolor="#bacccf", lightcolor=PUTIH,
                           darkcolor=PUTIH, fieldbackground=PUTIH, foreground=TEKS)
            gaya.map(nama, bordercolor=[("focus", HIJAU)], fieldbackground=[("readonly", PUTIH)])
        kepala = tk.Frame(self, bg=PUTIH, padx=32, pady=14)
        kepala.pack(fill="x")
        logo(kepala).pack(side="left")
        label(kepala, "Agenda Maba", 21, tebal=True).pack(side="left", padx=11)
        label(kepala, "Tersimpan otomatis di perangkat ini", 13, REDUP).pack(side="right")
        label(kepala, "ⓘ", 16, HIJAU).pack(side="right", padx=7)
        tk.Frame(self, height=1, bg=GARIS).pack(fill="x")
        self.spanduk = tk.Canvas(self, height=140, bg="#105955", highlightthickness=0)
        self.spanduk.pack(fill="x", padx=32, pady=(23, 20))
        self.spanduk.bind("<Configure>", self.ringkasan)
        kolom = tk.Frame(self, bg=LATAR)
        kolom.pack(fill="both", expand=True, padx=32, pady=(0, 28))
        kolom.rowconfigure(0, weight=1)
        self.panel = {}
        for i, jadwal in enumerate((True, False)):
            kolom.columnconfigure(i, weight=1, uniform="panel")
            panel = Panel(kolom, self, jadwal)
            panel.grid(row=0, column=i, sticky="nsew", padx=(0, 10) if jadwal else (10, 0))
            self.panel[jadwal] = panel
        self.bind("<MouseWheel>", self.roda)
        self.perbarui()
        self.after(30000, self.cek_tanggal)

    def hari_ini(self):
        return HARI[self.tanggal.weekday()]

    def ringkasan(self, event=None):
        k = self.spanduk
        k.delete("all")
        gambar_kampus(k, k.winfo_width())
        sekarang = self.tanggal
        kelas = sum(j.hari == self.hari_ini() for j in self.agenda.jadwal)
        aktif = sum(t.status() != "Selesai" for t in self.agenda.tugas)
        k.create_text(29, 29, text="HARI INI", font=font(12, True), fill="#a7e6cf", anchor="w")
        k.create_text(28, 65, text=f"{self.hari_ini()}, {sekarang.day} {BULAN[sekarang.month]} {sekarang.year}",
                      font=font(30, True), fill=PUTIH, anchor="w")
        k.create_text(29, 106, text=f"{kelas} kelas hari ini     •     {aktif} tugas aktif",
                      font=font(16), fill="#e2f6ee", anchor="w")

    def perbarui(self):
        self.tanggal = date.today()
        self.ringkasan()
        for panel in self.panel.values():
            panel.tampilkan()

    def roda(self, event):
        widget = event.widget
        while widget and not isinstance(widget, Panel):
            widget = widget.master
        if widget and widget.gulir.winfo_ismapped():
            widget.area.yview_scroll(-1 if event.delta > 0 else 1, "units")

    def cek_tanggal(self):
        if self.tanggal != date.today():
            self.perbarui()
        self.after(30000, self.cek_tanggal)

    def selesaikan(self, tugas):
        if messagebox.askyesno("Tandai selesai", f'Tandai “{tugas.judul}” sebagai selesai?', parent=self):
            try:
                self.agenda.selesaikan(tugas)
            except (KesalahanData, ValueError) as masalah:
                messagebox.showerror("Gagal menandai tugas", str(masalah), parent=self)
                return
            self.perbarui()


if __name__ == "__main__":
    try:
        aplikasi = AgendaMaba()
    except KesalahanData as masalah:
        messagebox.showerror("Gagal membuka agenda", str(masalah))
    else:
        aplikasi.mainloop()
