#GUI dan logic nya

from __future__ import annotations

import queue
import threading
import tkinter as tk
from datetime import datetime
from tkinter import ttk

from prayer_api import API_DOCS_URL, PrayerAPIError, fetch_prayer_times


# -----------------------------------------------------------------------------
# Konfigurasi tampilan
# -----------------------------------------------------------------------------
WINDOW_WIDTH = 425
WINDOW_HEIGHT = 683

GREEN = "#256900"
DARK_GREEN = "#1F5B00"
YELLOW = "#EFBF04"
RED = "#C84242"
WHITE = "#FFFFFF"
CARD = "#F0F0F0"
TEXT = "#171717"
MUTED = "#858585"
BLUE = "#168FE5"
MINT = "#CFFFD8"

BULAN = (
    "Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
    "Jul", "Agu", "Sep", "Okt", "Nov", "Des",
)
HARI = (
    "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu",
)

KOTA = [
    ("Ambon, Maluku", "ambon"),
    ("Balikpapan, Kalimantan Timur", "balikpapan"),
    ("Bandar Lampung, Lampung", "bandar-lampung"),
    ("Bandung, Jawa Barat", "bandung"),
    ("Banda Aceh, Aceh", "banda-aceh"),
    ("Banjarmasin, Kalimantan Selatan", "banjarmasin"),
    ("Banjarbaru, Kalimantan Selatan", "banjarbaru"),
    ("Batam, Kepulauan Riau", "batam"),
    ("Bekasi, Jawa Barat", "bekasi"),
    ("Bengkulu, Bengkulu", "bengkulu"),
    ("Bogor, Jawa Barat", "bogor"),
    ("Bondowoso, Jawa Timur", "bondowoso"),
    ("Bontang, Kalimantan Timur", "bontang"),
    ("Bukittinggi, Sumatera Barat", "bukittinggi"),
    ("Ciamis, Jawa Barat", "ciamis"),
    ("Cianjur, Jawa Barat", "cianjur"),
    ("Cilacap, Jawa Tengah", "cilacap"),
    ("Cilegon, Banten", "cilegon"),
    ("Cirebon, Jawa Barat", "cirebon"),
    ("Depok, Jawa Barat", "depok"),
    ("Denpasar, Bali", "denpasar"),
    ("Garut, Jawa Barat", "garut"),
    ("Gorontalo, Gorontalo", "gorontalo"),
    ("Jakarta Pusat, DKI Jakarta", "jakarta-pusat"),
    ("Jakarta Selatan, DKI Jakarta", "jakarta-selatan"),
    ("Jakarta Barat, DKI Jakarta", "jakarta-barat"),
    ("Jakarta Timur, DKI Jakarta", "jakarta-timur"),
    ("Jakarta Utara, DKI Jakarta", "jakarta-utara"),
    ("Jambi, Jambi", "jambi"),
    ("Jayapura, Papua", "jayapura"),
    ("Kediri, Jawa Timur", "kediri"),
    ("Kendari, Sulawesi Tenggara", "kendari"),
    ("Kupang, Nusa Tenggara Timur", "kupang"),
    ("Madiun, Jawa Timur", "madiun"),
    ("Magelang, Jawa Tengah", "magelang"),
    ("Makassar, Sulawesi Selatan", "makassar"),
    ("Malang, Jawa Timur", "malang"),
    ("Manado, Sulawesi Utara", "manado"),
    ("Mataram, Nusa Tenggara Barat", "mataram"),
    ("Medan, Sumatera Utara", "medan"),
    ("Padang, Sumatera Barat", "padang"),
    ("Palangka Raya, Kalimantan Tengah", "palangka-raya"),
    ("Palembang, Sumatera Selatan", "palembang"),
    ("Palu, Sulawesi Tengah", "palu"),
    ("Pangkal Pinang, Kepulauan Bangka Belitung", "pangkal-pinang"),
    ("Parepare, Sulawesi Selatan", "parepare"),
    ("Pasuruan, Jawa Timur", "pasuruan"),
    ("Pekalongan, Jawa Tengah", "pekalongan"),
    ("Pekanbaru, Riau", "pekanbaru"),
    ("Pematangsiantar, Sumatera Utara", "pematangsiantar"),
    ("Pontianak, Kalimantan Barat", "pontianak"),
    ("Probolinggo, Jawa Timur", "probolinggo"),
    ("Purwakarta, Jawa Barat", "purwakarta"),
    ("Purwokerto, Jawa Tengah", "purwokerto"),
    ("Salatiga, Jawa Tengah", "salatiga"),
    ("Samarinda, Kalimantan Timur", "samarinda"),
    ("Semarang, Jawa Tengah", "semarang"),
    ("Serang, Banten", "serang"),
    ("Singkawang, Kalimantan Barat", "singkawang"),
    ("Solo / Surakarta, Jawa Tengah", "surakarta"),
    ("Sorong, Papua Barat Daya", "sorong"),
    ("Subang, Jawa Barat", "subang"),
    ("Sukabumi, Jawa Barat", "sukabumi"),
    ("Surabaya, Jawa Timur", "surabaya"),
    ("Surakarta, Jawa Tengah", "surakarta"),
    ("Tangerang, Banten", "tangerang"),
    ("Tangerang Selatan, Banten", "tangerang-selatan"),
    ("Tanjungpinang, Kepulauan Riau", "tanjungpinang"),
    ("Tarakan, Kalimantan Utara", "tarakan"),
    ("Tasikmalaya, Jawa Barat", "tasikmalaya"),
    ("Tegal, Jawa Tengah", "tegal"),
    ("Yogyakarta, DI Yogyakarta", "yogyakarta"),
]

SHALAT = [
    ("Subuh", "subuh"),
    ("Dzuhur", "dzuhur"),
    ("Ashar", "ashar"),
    ("Maghrib", "maghrib"),
    ("Isya", "isya"),
]

API_BASE_URL = "https://www.muslimkita.id/api/jadwal-sholat/v1"
API_DOCS_URL = "https://www.muslimkita.id/developer/"
KOTA_PLACEHOLDER = "Pilih Kota mu Disini"


#-------------------------------------------------------------------------------Pemformatan Tanggal dan Waktu
def format_local_datetime(value: datetime) -> str:
    month = BULAN[value.month - 1]
    return (
        f"{value.day:02d} {month} {value.year}  |  " f"{value.hour:02d} : {value.minute:02d} : {value.second:02d}"
    )


class PrayerTrackerApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Prayer Tracker")
        self.root.configure(bg=WHITE)
        self.root.resizable(False, False)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")

        self.city_to_slug = {label: slug for label, slug in KOTA}
        self.city_var = tk.StringVar(value=KOTA_PLACEHOLDER)
        self.check_vars = {
            key: tk.BooleanVar(value=False) for _, key in SHALAT
        }
        self.time_labels: dict[str, tk.Label] = {}
        self.active_city_label: str | None = None
        self.active_city_slug: str | None = None
        self.active_date = datetime.now().date()
        self.fetch_queue: queue.Queue = queue.Queue()
        self.fetch_in_progress = False

        self._build_ui()
        self._update_clock()

#------------------------------------------------------------------Header
    def _build_ui(self) -> None:

        #Header
        header = tk.Frame(self.root, bg=GREEN, height=114)
        header.place(x=0, y=0, width=WINDOW_WIDTH, height=114)

        #Judul aplikasi dan subjudul.
        tk.Label(
            header,
            text="Prayer Tracker",
            bg=GREEN,
            fg=WHITE,
            font=("Arial", 22, "bold"),
        ).place(x=0, y=20, width=WINDOW_WIDTH)

        tk.Label(
            header,
            text="Pelacak Jadwal Shalat",
            bg=GREEN,
            fg=WHITE,
            font=("Arial", 11, "bold"),
        ).place(x=0, y=57, width=WINDOW_WIDTH)

        #Label jam dan tanggal
        self.clock_label = tk.Label(
            header,
            text="",
            bg=GREEN,
            fg=YELLOW,
            font=("Arial", 12, "bold"),
        )
        self.clock_label.place(x=0, y=86, width=WINDOW_WIDTH)

#---------------------------------------------------------------------------------Panel pemilihan kota.
        #Kotak pemilihan kota.
        city_card = tk.Frame(
            self.root, bg=CARD, highlightbackground=BLUE,
            highlightthickness=2,
        )
        city_card.place(x=16, y=125, width=393, height=103)

        #Label pilih kota
        tk.Label(
            city_card,
            text="Pilih Kota:",
            bg=CARD,
            fg=TEXT,
            font=("Arial", 10, "bold"),
            anchor="w",
        ).place(x=14, y=8, width=350, height=18)

        style = ttk.Style(self.root)
        style.configure("City.TCombobox", padding=(7, 4), font=("Arial", 10))

        #Kotak combobox untuk memilih kota.
        self.city_combo = ttk.Combobox(
            city_card,
            textvariable=self.city_var,
            values=[KOTA_PLACEHOLDER] + [label for label, _ in KOTA],
            state="readonly",
            style="City.TCombobox",
        )
        self.city_combo.set(KOTA_PLACEHOLDER)
        self.city_combo.place(x=12, y=30, width=369, height=30)

        #Label status kota, menampilkan pesan sukses atau kesalahan.
        self.city_status_label = tk.Label(
            city_card,
            text="Pilih kota, lalu tekan Perbarui.",
            bg=CARD,
            fg=MUTED,
            font=("Arial", 8, "bold"),
            anchor="w",
        )
        self.city_status_label.place(x=14, y=69, width=265, height=20)

        #Button Perbarui jadwal shalat
        self.update_button = tk.Button(
            city_card,
            text="Perbarui",
            command=self.on_update_city,
            bg=GREEN,
            fg=YELLOW,
            activebackground=DARK_GREEN,
            activeforeground=YELLOW,
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            bd=0,
        )
        self.update_button.place(x=298, y=67, width=83, height=32)

#-------------------------------------------------------------Progress dan checklist
        #Kotak progres shalat hari ini.
        progress_card = tk.Frame(
            self.root, bg=CARD, bd=1, relief="solid",
        )
        progress_card.place(x=16, y=237, width=393, height=86)

        #Teks "Progres Shalat Hari Ini"
        tk.Label(
            progress_card,
            text="Progres Shalat Hari Ini:",
            bg=CARD,
            fg=TEXT,
            font=("Arial", 10, "bold"),
            anchor="w",
        ).place(x=22, y=9, width=330, height=18)

        #Teks Counter progres shalat
        self.progress_label = tk.Label(
            progress_card,
            text="0 / 5 Shalat Selesai",
            bg=CARD,
            fg=GREEN,
            font=("Arial", 14, "bold"),
            anchor="w",
        )
        self.progress_label.place(x=22, y=34, width=330, height=22)

        #Kata Motivasi
        self.progress_message = tk.Label(
            progress_card,
            text="Ayo Selesaikan Shalat 5 Waktu!!",
            bg=CARD,
            fg=MUTED,
            font=("Arial", 9, "bold"),
            anchor="w",
        )
        self.progress_message.place(x=22, y=61, width=345, height=17)

#-------------------------------------------------------------Judul checklist dan jadwal shalat
        self.schedule_heading = tk.Label(
            self.root,
            text="Jadwal & Checklist Hari Ini",
            bg=WHITE,
            fg=GREEN,
            font=("Arial", 11, "bold"),
            anchor="w",
        )
        self.schedule_heading.place(x=16, y=331, width=393, height=21)

#-------------------------------------------------------------Checklist shalat
        row_y = 357
        row_height = 39
        row_gap = 6
        for index, (prayer_name, key) in enumerate(SHALAT):
            row = tk.Frame(
                self.root,
                bg=CARD,
                bd=1,
                relief="solid",
            )
            row.place(
                x=16,
                y=row_y + index * (row_height + row_gap),
                width=393,
                height=row_height,
            )

            check = tk.Checkbutton(
                row,
                text=prayer_name,
                variable=self.check_vars[key],
                bg=CARD,
                activebackground=CARD,
                fg=TEXT,
                activeforeground=TEXT,
                selectcolor=MINT,
                font=("Arial", 11, "bold"),
                anchor="w",
                padx=8,
                bd=0,
                highlightthickness=0,
                cursor="hand2",
            )
            check.place(x=3, y=0, width=205, height=row_height - 2)

            time_label = tk.Label(
                row,
                text="--:--",
                bg=CARD,
                fg=GREEN,
                font=("Arial", 10, "bold"),
                anchor="e",
            )
            time_label.place(x=285, y=0, width=90, height=row_height - 2)
            self.time_labels[key] = time_label

#-------------------------------------------------------------Tombol Reset dan Submit
        self.reset_button = tk.Button(
            self.root,
            text="Reset Checklist",
            command=self.on_reset,
            bg=RED,
            fg=YELLOW,
            activebackground="#AC3030",
            activeforeground=YELLOW,
            font=("Arial", 9, "bold"),
            relief="flat",
            cursor="hand2",
            bd=0,
        )
        self.reset_button.place(x=16, y=587, width=101, height=34)

        self.submit_button = tk.Button(
            self.root,
            text="Submit",
            command=self.on_submit,
            bg=GREEN,
            fg=YELLOW,
            activebackground=DARK_GREEN,
            activeforeground=YELLOW,
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            bd=0,
        )
        self.submit_button.place(x=337, y=587, width=72, height=34)

#-------------------------------------------------------------Sumber API
        self.source_link = tk.Label(
            self.root,
            text="Data jadwal: MuslimKita.id",
            bg=WHITE,
            fg="#777777",
            font=("Arial", 8, "underline"),
            cursor="hand2",
        )
        self.source_link.place(x=0, y=641, width=WINDOW_WIDTH, height=18)
        self.source_link.bind(
            "<Button-1>",
            lambda _event: self._open_source_docs(),
        )

#-------------------------------------------------------------------------------------------------------------------

    # --------------------------------------------------------- Clock/date
    def _update_clock(self) -> None:
        now = datetime.now()
        self.clock_label.config(text=format_local_datetime(now))
        weekday = HARI[now.weekday()]
        self.schedule_heading.config(text=f"Jadwal & Checklist Hari {weekday}")

        # Jika tanggal komputer berubah saat aplikasi masih terbuka, ambil
        # ulang jadwal harian untuk kota yang terakhir berhasil disimpan.
        if now.date() != self.active_date:
            self.active_date = now.date()
            if self.active_city_slug and self.active_city_label:
                self._start_fetch(
                    self.active_city_label,
                    self.active_city_slug,
                    show_success_message=False,
                )

        self.root.after(1000, self._update_clock)

    # ---------------------------------------------------------- API access
    def on_update_city(self) -> None:
        selected_city = self.city_var.get().strip()
        if not selected_city or selected_city == KOTA_PLACEHOLDER:
            self._set_city_status(
                "Pilih kota terlebih dahulu.", color=RED
            )
            return

        slug = self.city_to_slug.get(selected_city)
        if not slug:
            self._set_city_status("Kota tidak dikenali.", color=RED)
            return

        self._start_fetch(selected_city, slug, show_success_message=True)

    def _start_fetch(
        self,
        city_label: str,
        city_slug: str,
        show_success_message: bool,
    ) -> None:
        if self.fetch_in_progress:
            return

        self.fetch_in_progress = True
        self.update_button.config(state="disabled", text="Memuat...")
        self._set_city_status("Sedang mengambil jadwal shalat...", color=MUTED)

        prayer_date = datetime.now().strftime("%Y-%m-%d")
        worker = threading.Thread(
            target=self._fetch_worker,
            args=(city_label, city_slug, prayer_date, show_success_message),
            daemon=True,
        )
        worker.start()
        self.root.after(150, self._poll_fetch_queue)

    def _fetch_worker(
        self,
        city_label: str,
        city_slug: str,
        prayer_date: str,
        show_success_message: bool,
    ) -> None:
        #Ambil jadwal melalui service API tanpa memblokir GUI
        try:
            times = fetch_prayer_times(city_slug, prayer_date)
            self.fetch_queue.put((
                True,
                city_label,
                city_slug,
                times,
                show_success_message,
                None,
            ))
        except PrayerAPIError as exc:
            self.fetch_queue.put((False, None, None, None, False, str(exc)))
        except Exception as exc:
            # Kesalahan tak terduga tetap dikirim ke GUI sebagai pesan status.
            self.fetch_queue.put((
                False,
                None,
                None,
                None,
                False,
                f"Jadwal gagal dimuat: {exc}",
            ))

    def _poll_fetch_queue(self) -> None:
        try:
            result = self.fetch_queue.get_nowait()
        except queue.Empty:
            if self.fetch_in_progress:
                self.root.after(150, self._poll_fetch_queue)
            return

        success, city_label, city_slug, times, show_success, error_message = result
        self.fetch_in_progress = False
        self.update_button.config(state="normal", text="Perbarui")

        if success:
            self.active_city_label = city_label
            self.active_city_slug = city_slug
            for key, label in self.time_labels.items():
                label.config(text=times.get(key, "--:--"))

            if show_success:
                self._set_city_status(
                    "Pilihanmu Berhasil Disimpan!!", color=GREEN
                )
            else:
                self._set_city_status(
                    f"Jadwal {city_label.split(',')[0]} diperbarui.",
                    color=GREEN,
                )
        else:
            self._set_city_status(
                error_message or "Jadwal gagal dimuat.", color=RED
            )

    def _set_city_status(self, message: str, color: str) -> None:
        self.city_status_label.config(text=message, fg=color)

    def _open_source_docs(self) -> None:
        import webbrowser
        webbrowser.open(API_DOCS_URL)

    # --------------------------------------------------------- Checklist
    def on_submit(self) -> None:
        #Periksa berapa banyak shalat yang sudah dicentang dan perbarui label progres.
        completed = sum(1 for variable in self.check_vars.values() if variable.get())
        self.progress_label.config(text=f"{completed} / 5 Shalat Selesai")

        if completed == 5:
            message = "Alhamdulillah, semua shalat sudah dicentang!"
        elif completed == 0:
            message = "Ayo Selesaikan Shalat 5 Waktu!!"
        else:
            message = "Terus lanjutkan checklist shalatmu!"
        self.progress_message.config(text=message)

    def on_reset(self) -> None:
        #Reset semua checklist shalat dan perbarui label progres.
        for variable in self.check_vars.values():
            variable.set(False)
        self.progress_label.config(text="0 / 5 Shalat Selesai")
        self.progress_message.config(text="Ayo Selesaikan Shalat 5 Waktu!!")
