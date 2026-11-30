#Run Dari Sini

import tkinter as tk

from gui import PrayerTrackerApp


def main() -> None:
    root = tk.Tk()
    PrayerTrackerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
