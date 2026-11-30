#API untuk mengambil jadwal shalat


from __future__ import annotations

import json
import re
import urllib.error
import urllib.request


API_BASE_URL = "https://www.muslimkita.id/api/jadwal-sholat/v1"
API_DOCS_URL = "https://www.muslimkita.id/developer/"


class PrayerAPIError(Exception):
    """Kesalahan yang terjadi saat meminta atau membaca jadwal shalat."""


def extract_prayer_times(payload: dict) -> dict[str, str]:
    #Ambil lima waktu shalat dari respons API dan normalkan format waktunya
    data = payload.get("data", payload)
    schedule = data.get("jadwal") if isinstance(data, dict) else None
    if not isinstance(schedule, dict):
        schedule = data if isinstance(data, dict) else {}

    aliases = {
        "subuh": ("subuh", "shubuh", "fajr"),
        "dzuhur": ("dzuhur", "zuhur", "dhuhr"),
        "ashar": ("ashar", "asr"),
        "maghrib": ("maghrib",),
        "isya": ("isya", "isha"),
    }

    result: dict[str, str] = {}
    for prayer_key, possible_keys in aliases.items():
        raw_value = next(
            (schedule[key] for key in possible_keys if schedule.get(key)),
            None,
        )
        if raw_value is None:
            raise PrayerAPIError(
                f"Waktu {prayer_key} tidak ditemukan pada respons API."
            )

        # API dapat memakai titik (04.15) atau titik dua (04:15).
        match = re.search(r"(\d{1,2}[:.]\d{2})", str(raw_value))
        if not match:
            raise PrayerAPIError(f"Format waktu {prayer_key} tidak dikenali.")

        normalized_time = match.group(1).replace(".", ":")
        hour, minute = map(int, normalized_time.split(":"))
        if hour > 23 or minute > 59:
            raise PrayerAPIError(f"Nilai waktu {prayer_key} tidak valid.")

        result[prayer_key] = f"{hour:02d}:{minute:02d}"

   
    return result


def fetch_prayer_times(
    city_slug: str,
    prayer_date: str,
    timeout: int = 12,
) -> dict[str, str]:
    #Meminta jadwal shalat untuk kota dan tanggal tertentu.
    url = (
        f"{API_BASE_URL}/{city_slug}/" f"?tanggal={prayer_date}&metode=kemenag"
    )
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "PrayerTracker/1.0",
            "Accept": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise PrayerAPIError(
            f"Server menolak permintaan (HTTP {exc.code})."
        ) from exc
    except urllib.error.URLError as exc:
        message = "Tidak ada koneksi internet atau server tidak dapat dijangkau."
        if getattr(exc, "reason", None):
            message += f" ({exc.reason})"
        raise PrayerAPIError(message) from exc
    except TimeoutError as exc:
        raise PrayerAPIError(
            "Waktu koneksi habis. Coba tekan Perbarui kembali."
        ) from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise PrayerAPIError(
            "Respons server tidak dapat dibaca sebagai JSON yang valid."
        ) from exc

    if not isinstance(payload, dict):
        raise PrayerAPIError("Format data jadwal dari server tidak valid.")

    # API bisa mengembalikan pesan error meskipun HTTP status 200.
    if payload.get("error"):
        raise PrayerAPIError(str(payload["error"]))

    return extract_prayer_times(payload)
