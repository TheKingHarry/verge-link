"""VergeLink Monitor - concept app.

Shows SAMPLE DATA only. No real pods are installed.
The Bluetooth camera pairing scans for nearby devices with the bleak library.
Pairing a real camera depends on its firmware, which is not yet set up.
"""
import asyncio
import ctypes
import os
import sys
import threading
import tkinter as tk
from tkinter import ttk

try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

try:
    from bleak import BleakClient, BleakScanner
    BLE_OK = True
except Exception:
    BLE_OK = False

DARK = "#2f3a12"
ACCENT = "#dfff70"
MID = "#55691f"
BG = "#f7f9f3"
WHITE = "#ffffff"
TEXT = "#1d2410"
FONT = "Segoe UI"

SAMPLE_PODS = [
    ("P1", "Verge near Reserve A", "Sample: OK", "Sample: 60%", "0"),
    ("P2", "Driveway crossing", "Sample: Check", "Sample: 35%", "1"),
    ("P3", "Pod + tree 2", "Sample: OK", "Sample: 50%", "2"),
    ("P4", "60 degree corner", "Sample: OK", "Sample: 45%", "0"),
]


def _icon_path():
    """Find the logo .ico both in a built exe (PyInstaller unpacks to _MEIPASS) and when run from source."""
    base = getattr(sys, "_MEIPASS", None)
    candidates = []
    if base:
        candidates.append(os.path.join(base, "verge_link.ico"))
    candidates.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon", "verge_link.ico"))
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def _set_taskbar_identity():
    """Windows groups the window under its own app id, so the taskbar shows our logo, not Python's."""
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("TripleT.VergeLink.Monitor")
    except Exception:
        pass


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("VergeLink Monitor")
        icon = _icon_path()
        if icon:
            try:
                self.iconbitmap(icon)
            except tk.TclError:
                pass
        self.geometry("760x480")
        self.minsize(640, 420)
        self.configure(bg=BG)
        self._style()

        header = tk.Frame(self, bg=DARK)
        header.pack(fill="x")
        tk.Label(header, text="VERGELINK", bg=DARK, fg=ACCENT, font=(FONT, 15, "bold"),
                 padx=18, pady=12).pack(side="left")
        tk.Label(header, text="SAMPLE DATA ONLY", bg=DARK, fg=ACCENT, font=(FONT, 9),
                 padx=18).pack(side="right")

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=18, pady=14)

        nb = ttk.Notebook(body, style="V.TNotebook")
        nb.pack(fill="both", expand=True)
        nb.add(self._pods_tab(nb), text="Pods")
        nb.add(self._map_tab(nb), text="Map")
        nb.add(self._alerts_tab(nb), text="Alerts")
        nb.add(self._camera_tab(nb), text="Add camera")

        footer = tk.Label(self, text="Concept demo. Not connected to any real pod.",
                          bg=BG, fg=MID, font=(FONT, 9))
        footer.pack(side="bottom", pady=(0, 8))

    def _style(self):
        st = ttk.Style(self)
        try:
            st.theme_use("clam")
        except tk.TclError:
            pass
        st.configure("V.TNotebook", background=BG, borderwidth=0)
        st.configure("V.TNotebook.Tab", padding=(16, 8), font=(FONT, 10), background=BG, foreground=MID)
        st.map("V.TNotebook.Tab", background=[("selected", WHITE)], foreground=[("selected", DARK)])
        st.configure("Treeview", font=(FONT, 10), rowheight=28, background=WHITE, fieldbackground=WHITE, foreground=TEXT)
        st.configure("Treeview.Heading", font=(FONT, 10, "bold"), background=BG, foreground=MID)
        st.configure("Accent.TButton", font=(FONT, 10, "bold"), background=DARK, foreground=ACCENT, padding=(14, 8))
        st.map("Accent.TButton", background=[("active", MID)])

    def _card(self, parent):
        f = tk.Frame(parent, bg=WHITE, highlightbackground="#dde5c8", highlightthickness=1)
        return f

    def _pods_tab(self, nb):
        f = tk.Frame(nb, bg=BG, padx=12, pady=12)
        card = self._card(f)
        card.pack(fill="both", expand=True)
        cols = ("id", "site", "status", "water", "sightings")
        tree = ttk.Treeview(card, columns=cols, show="headings", height=8)
        heads = {"id": "Pod", "site": "Location", "status": "Status", "water": "Water left",
                 "sightings": "Sightings (sample)"}
        for c in cols:
            tree.heading(c, text=heads[c], anchor="w")
            tree.column(c, width=150 if c == "site" else 120, anchor="w")
        for row in SAMPLE_PODS:
            tree.insert("", "end", values=row)
        tree.pack(fill="both", expand=True, padx=12, pady=12)
        return f

    def _map_tab(self, nb):
        f = tk.Frame(nb, bg=BG, padx=12, pady=12)
        card = self._card(f)
        card.pack(fill="both", expand=True)
        tk.Label(card, text="Reserve A", bg=WHITE, fg=DARK, font=(FONT, 11, "bold")).pack(pady=(40, 6))
        row = tk.Frame(card, bg=WHITE)
        row.pack()
        for i, pod in enumerate(SAMPLE_PODS):
            tk.Label(row, text=pod[0], bg=ACCENT, fg=DARK, font=(FONT, 10, "bold"),
                     padx=12, pady=8).pack(side="left", padx=6)
        tk.Label(card, text="Reserve B", bg=WHITE, fg=DARK, font=(FONT, 11, "bold")).pack(pady=(6, 10))
        tk.Label(card, text="Sample layout, not a real survey.", bg=WHITE, fg=MID,
                 font=(FONT, 9)).pack(pady=(0, 30))
        return f

    def _alerts_tab(self, nb):
        f = tk.Frame(nb, bg=BG, padx=12, pady=12)
        card = self._card(f)
        card.pack(fill="both", expand=True)
        for text in ("Sample alert: P2 water level low", "Sample alert: P4 corner cover needs a check"):
            tk.Label(card, text=text, bg=WHITE, fg=TEXT, font=(FONT, 11), anchor="w").pack(
                fill="x", padx=20, pady=10)
        tk.Label(card, text="Demo only. Alerts are not generated from real pods.", bg=WHITE, fg=MID,
                 font=(FONT, 9), anchor="w").pack(fill="x", padx=20, pady=(16, 0))
        return f

    def _camera_tab(self, nb):
        f = tk.Frame(nb, bg=BG, padx=12, pady=12)
        card = self._card(f)
        card.pack(fill="both", expand=True)
        inner = tk.Frame(card, bg=WHITE, padx=18, pady=16)
        inner.pack(fill="both", expand=True)

        tk.Label(inner, text="Add a camera over Bluetooth", bg=WHITE, fg=DARK,
                 font=(FONT, 13, "bold"), anchor="w").pack(fill="x")
        steps = ("1. Turn the camera on and put it in pairing mode.\n"
                 "2. Press Scan. Nearby devices appear below.\n"
                 "3. Select your camera and press Pair.")
        tk.Label(inner, text=steps, bg=WHITE, fg=TEXT, font=(FONT, 10), justify="left",
                 anchor="w").pack(fill="x", pady=(8, 12))

        bar = tk.Frame(inner, bg=WHITE)
        bar.pack(fill="x")
        self.scan_btn = ttk.Button(bar, text="Scan", style="Accent.TButton", command=self._scan)
        self.scan_btn.pack(side="left")
        self.pair_btn = ttk.Button(bar, text="Pair", command=self._pair, state="disabled")
        self.pair_btn.pack(side="left", padx=8)

        self.device_list = tk.Listbox(inner, height=6, font=(FONT, 10), relief="flat",
                                      highlightbackground="#dde5c8", highlightthickness=1,
                                      activestyle="none", selectbackground=ACCENT, selectforeground=DARK)
        self.device_list.pack(fill="both", expand=True, pady=(12, 8))
        self.device_list.bind("<<ListboxSelect>>", lambda e: self.pair_btn.configure(
            state="normal" if self.device_list.curselection() else "disabled"))
        self.devices = []

        self.status = tk.Label(inner, text="Ready to scan.", bg=WHITE, fg=MID, font=(FONT, 9), anchor="w")
        self.status.pack(fill="x")
        return f

    def _set_status(self, text):
        self.after(0, lambda: self.status.configure(text=text))

    def _scan(self):
        if not BLE_OK:
            self.status.configure(text="Bluetooth library not found in this build.")
            return
        self.scan_btn.configure(state="disabled")
        self.device_list.delete(0, "end")
        self.devices = []
        self._set_status("Scanning for 6 seconds...")

        def worker():
            try:
                found = asyncio.run(BleakScanner.discover(timeout=6.0))
                items = [(d.name or "Unnamed device", d.address) for d in found]
                self.after(0, lambda: self._scan_done(items))
            except Exception as exc:
                msg = str(exc)
                self.after(0, lambda: self._scan_failed(msg))

        threading.Thread(target=worker, daemon=True).start()

    def _scan_done(self, items):
        self.scan_btn.configure(state="normal")
        self.devices = items
        for name, addr in items:
            self.device_list.insert("end", f"{name}    {addr}")
        self.status.configure(text=f"Found {len(items)} device(s)." if items else "No devices found. Check the camera is on.")

    def _scan_failed(self, msg):
        self.scan_btn.configure(state="normal")
        self.status.configure(text=f"Scan failed: {msg}")

    def _pair(self):
        sel = self.device_list.curselection()
        if not sel:
            return
        name, addr = self.devices[sel[0]]
        self.pair_btn.configure(state="disabled")
        self._set_status(f"Pairing with {name}...")

        async def connect():
            async with BleakClient(addr, timeout=15.0) as client:
                return client.is_connected

        def worker():
            try:
                ok = asyncio.run(connect())
                msg = f"Reached {name}. Camera setup is not built yet." if ok else f"Could not reach {name}."
            except Exception as exc:
                msg = f"Connection failed: {exc}"
            self.after(0, lambda: (self._set_status(msg), self.pair_btn.configure(state="normal")))

        threading.Thread(target=worker, daemon=True).start()


if __name__ == "__main__":
    _set_taskbar_identity()
    App().mainloop()
