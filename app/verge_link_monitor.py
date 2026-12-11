"""VergeLink Monitor - concept app (SAMPLE DATA ONLY).

No real pods are installed. Every number on screen is made-up sample data
to show what the monitoring app would look like.
"""
import tkinter as tk
from tkinter import ttk

try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

SAMPLE_PODS = [
    {"id": "P1", "site": "Verge near Reserve A", "status": "Sample: OK", "water": "Sample: 60%", "sightings": 0},
    {"id": "P2", "site": "Driveway crossing", "status": "Sample: Check", "water": "Sample: 35%", "sightings": 1},
    {"id": "P3", "site": "Pod + tree 2", "status": "Sample: OK", "water": "Sample: 50%", "sightings": 2},
    {"id": "P4", "site": "60 degree corner", "status": "Sample: OK", "water": "Sample: 45%", "sightings": 0},
]

MAP_TEXT = """Reserve A  --  P1  --  P2  --  P3  --  P4  --  Reserve B
(sample layout, not a real survey)"""

ALERTS = [
    "Sample alert: P2 water level low (demo only)",
    "Sample alert: P4 corner cover needs a check (demo only)",
]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("VergeLink Monitor (sample)")
        self.geometry("720x420")
        self.configure(bg="#f4f7ee")

        banner = tk.Label(self, text="SAMPLE DATA ONLY - no pods are installed yet",
                          bg="#2f3a12", fg="#dfff70", font=("Segoe UI", 10, "bold"), pady=6)
        banner.pack(fill="x")

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=12, pady=12)

        pods = tk.Frame(nb, bg="#ffffff")
        cols = ("id", "site", "status", "water", "sightings")
        tree = ttk.Treeview(pods, columns=cols, show="headings", height=8)
        headers = {"id": "Pod", "site": "Location", "status": "Status",
                   "water": "Water left", "sightings": "Sightings (sample)"}
        for c in cols:
            tree.heading(c, text=headers[c])
            tree.column(c, width=130 if c == "site" else 110, anchor="w")
        for p in SAMPLE_PODS:
            tree.insert("", "end", values=(p["id"], p["site"], p["status"], p["water"], p["sightings"]))
        tree.pack(fill="both", expand=True, padx=10, pady=10)
        nb.add(pods, text="Pods")

        mapf = tk.Frame(nb, bg="#ffffff")
        tk.Label(mapf, text=MAP_TEXT, bg="#ffffff", font=("Consolas", 11), justify="left").pack(padx=20, pady=30)
        nb.add(mapf, text="Map")

        alerts = tk.Frame(nb, bg="#ffffff")
        for a in ALERTS:
            tk.Label(alerts, text=a, bg="#ffffff", anchor="w", font=("Segoe UI", 11)).pack(fill="x", padx=20, pady=6)
        nb.add(alerts, text="Alerts")


if __name__ == "__main__":
    App().mainloop()
