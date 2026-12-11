"""VergeLink Monitor - concept app.

Shows SAMPLE DATA only. No real pods are installed.
The Bluetooth camera pairing scans for nearby devices with the bleak library.
Pairing a real camera depends on its firmware, which is not yet set up.
"""
import asyncio
import ctypes
import os
import re
import sys
import queue
import threading
import tkinter as tk

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

try:
    from bleak import BleakClient, BleakScanner
    BLE_OK = True
except Exception:
    BLE_OK = False

# Same palette as the website
DK = "#2f3a12"
LIME = "#dfff70"
MID = "#55691f"
BG = "#f4f7ee"
CARD = "#ffffff"
LINE = "#dfe7cc"
INK = "#1d2410"
SOFT = "#6b7a4a"
WARN = "#b7791f"
FONT = "Segoe UI"

SAMPLE_PODS = [
    ("P1", "Verge near Reserve A", "OK", "Sample: 60%", "0"),
    ("P2", "Driveway crossing", "Check", "Sample: 35%", "1"),
    ("P3", "Pod + tree 2", "OK", "Sample: 50%", "2"),
    ("P4", "60 degree corner", "OK", "Sample: 45%", "0"),
]

ALERTS = [
    ("P2 water level low", WARN),
    ("P4 corner cover needs a check", WARN),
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
    """Give Windows its own app id, so the taskbar groups the window under VergeLink and shows our logo."""
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("TripleT.VergeLink.Monitor")
    except Exception:
        pass


def _percent(text):
    m = re.search(r"(\d+)%", text)
    return int(m.group(1)) if m else 0


class FlatButton(tk.Button):
    """Flat button in the website style: solid colour, no border or bevel."""

    def __init__(self, parent, text, command, primary=False):
        self._primary = primary
        bg, fg = (DK, LIME) if primary else (CARD, DK)
        super().__init__(parent, text=text, command=command, font=(FONT, 10, "bold"),
                         bg=bg, fg=fg, activebackground=MID if primary else LINE,
                         activeforeground=LIME if primary else DK, disabledforeground="#a5b08a",
                         relief="flat", bd=0, highlightthickness=0, padx=18, pady=8, cursor="hand2")

    def set_enabled(self, enabled):
        if enabled:
            self.configure(state="normal", bg=DK if self._primary else CARD)
        else:
            self.configure(state="disabled", bg=LINE if not self._primary else "#c9d4b0")


class App(tk.Tk):
    def _post(self, fn):
        """Called from worker threads: hand the UI update to the main thread."""
        self._ui_q.put(fn)

    def _drain(self):
        try:
            while True:
                self._ui_q.get_nowait()()
        except queue.Empty:
            pass
        self.after(50, self._drain)

    def __init__(self):
        super().__init__()
        self._ui_q = queue.Queue()
        self.after(50, self._drain)
        self.title("VergeLink Monitor")
        self.iconname("VergeLink Monitor")
        icon = _icon_path()
        if icon:
            try:
                self.iconbitmap(icon)
            except tk.TclError:
                pass
        self.geometry("780x540")
        self.minsize(660, 460)
        self.configure(bg=BG)

        # Header bar
        header = tk.Frame(self, bg=DK, height=64)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="VergeLink", bg=DK, fg=LIME, font=(FONT, 16, "bold")).pack(side="left", padx=24)
        tk.Label(header, text="Monitor", bg=DK, fg="#c9d99a", font=(FONT, 11)).pack(side="left", pady=(4, 0))
        tk.Label(header, text="SAMPLE DATA", bg=DK, fg="#c9d99a", font=(FONT, 8, "bold")).pack(side="right", padx=24)

        # Tab bar
        self.tab_bar = tk.Frame(self, bg=BG)
        self.tab_bar.pack(fill="x", padx=24, pady=(16, 0))
        self.pages = {}
        self.tab_buttons = {}
        self.page_host = tk.Frame(self, bg=BG)
        self.page_host.pack(fill="both", expand=True, padx=24, pady=(8, 0))

        for name, builder in [("Pods", self._pods_page), ("Map", self._map_page),
                              ("Alerts", self._alerts_page), ("Add camera", self._camera_page)]:
            self._add_tab(name, builder)
        self._show("Pods")

        footer = tk.Label(self, text="Concept demo. Not connected to any real pod.",
                          bg=BG, fg=SOFT, font=(FONT, 9))
        footer.pack(side="bottom", pady=12)

    # ---- tabs -----------------------------------------------------------
    def _add_tab(self, name, builder):
        holder = tk.Frame(self.tab_bar, bg=BG)
        holder.pack(side="left", padx=(0, 22))
        btn = tk.Button(holder, text=name, font=(FONT, 10, "bold"), bg=BG, fg=SOFT,
                        activebackground=BG, activeforeground=DK, relief="flat", bd=0,
                        highlightthickness=0, padx=2, pady=6, cursor="hand2",
                        command=lambda n=name: self._show(n))
        btn.pack()
        bar = tk.Frame(holder, bg=BG, height=3, width=max(40, len(name) * 9))
        bar.pack(fill="x", pady=(2, 0))
        self.tab_buttons[name] = (btn, bar)

        page = tk.Frame(self.page_host, bg=BG)
        builder(page)
        self.pages[name] = page

    def _show(self, name):
        for n, page in self.pages.items():
            page.pack_forget()
        self.pages[name].pack(fill="both", expand=True)
        for n, (btn, bar) in self.tab_buttons.items():
            active = n == name
            btn.configure(fg=DK if active else SOFT)
            bar.configure(bg=LIME if active else BG)

    def _card(self, parent, pad=20):
        outer = tk.Frame(parent, bg=LINE, padx=1, pady=1)
        inner = tk.Frame(outer, bg=CARD, padx=pad, pady=pad)
        inner.pack(fill="both", expand=True)
        return outer, inner

    # ---- pages ----------------------------------------------------------
    def _pods_page(self, page):
        outer, inner = self._card(page)
        outer.pack(fill="both", expand=True, pady=16)
        tk.Label(inner, text="Your pods", bg=CARD, fg=DK, font=(FONT, 13, "bold"), anchor="w").pack(fill="x")
        tk.Label(inner, text="Water left and sightings are sample values.", bg=CARD, fg=SOFT,
                 font=(FONT, 9), anchor="w").pack(fill="x", pady=(2, 14))
        for pod_id, site, status, water, sightings in SAMPLE_PODS:
            row = tk.Frame(inner, bg=CARD)
            row.pack(fill="x", pady=6)
            tk.Label(row, text=pod_id, bg=CARD, fg=DK, font=(FONT, 11, "bold"), width=4, anchor="w").pack(side="left")
            tk.Label(row, text=site, bg=CARD, fg=INK, font=(FONT, 10), width=24, anchor="w").pack(side="left")
            pct = _percent(water)
            bar = tk.Canvas(row, width=170, height=8, bg=LINE, highlightthickness=0, bd=0)
            bar.pack(side="left", padx=(8, 8))
            bar.create_rectangle(0, 0, int(170 * pct / 100), 8, fill=MID, width=0)
            tk.Label(row, text=f"{pct}%", bg=CARD, fg=SOFT, font=(FONT, 9), width=5, anchor="w").pack(side="left")
            tk.Label(row, text=status, bg=CARD, fg=(MID if status == "OK" else WARN),
                     font=(FONT, 9, "bold")).pack(side="right")

    def _map_page(self, page):
        outer, inner = self._card(page)
        outer.pack(fill="both", expand=True, pady=16)
        tk.Label(inner, text="Verge map", bg=CARD, fg=DK, font=(FONT, 13, "bold"), anchor="w").pack(fill="x")
        tk.Label(inner, text="Sample layout, not a real survey.", bg=CARD, fg=SOFT,
                 font=(FONT, 9), anchor="w").pack(fill="x", pady=(2, 10))
        canvas = tk.Canvas(inner, width=680, height=260, bg=CARD, highlightthickness=0, bd=0)
        canvas.pack(fill="both", expand=True)
        canvas.create_rectangle(20, 40, 230, 220, fill="#e9f1d2", outline="")
        canvas.create_rectangle(450, 40, 660, 220, fill="#e9f1d2", outline="")
        canvas.create_text(125, 200, text="Reserve A", fill=DK, font=(FONT, 10, "bold"))
        canvas.create_text(555, 200, text="Reserve B", fill=DK, font=(FONT, 10, "bold"))
        canvas.create_line(230, 130, 450, 130, fill=MID, width=2, dash=(6, 4))
        spots = [(250, 130), (300, 130), (350, 130), (400, 130)]
        for (pod_id, *_), (x, y) in zip(SAMPLE_PODS, spots):
            canvas.create_oval(x - 14, y - 14, x + 14, y + 14, fill=DK, outline="")
            canvas.create_text(x, y, text=pod_id, fill=LIME, font=(FONT, 8, "bold"))

    def _alerts_page(self, page):
        outer, inner = self._card(page)
        outer.pack(fill="both", expand=True, pady=16)
        tk.Label(inner, text="Alerts", bg=CARD, fg=DK, font=(FONT, 13, "bold"), anchor="w").pack(fill="x")
        tk.Label(inner, text="Sample alerts, not generated from real pods.", bg=CARD, fg=SOFT,
                 font=(FONT, 9), anchor="w").pack(fill="x", pady=(2, 14))
        for text, colour in ALERTS:
            row = tk.Frame(inner, bg=CARD)
            row.pack(fill="x", pady=6)
            dot = tk.Canvas(row, width=12, height=12, bg=CARD, highlightthickness=0, bd=0)
            dot.pack(side="left", padx=(0, 12))
            dot.create_oval(1, 1, 11, 11, fill=colour, outline="")
            tk.Label(row, text=text, bg=CARD, fg=INK, font=(FONT, 11), anchor="w").pack(side="left")

    def _camera_page(self, page):
        outer, inner = self._card(page)
        outer.pack(fill="both", expand=True, pady=16)
        tk.Label(inner, text="Add a camera over Bluetooth", bg=CARD, fg=DK,
                 font=(FONT, 13, "bold"), anchor="w").pack(fill="x")
        tk.Label(inner, text="Camera setup is not built yet. Scanning only finds nearby devices.", bg=CARD,
                 fg=WARN, font=(FONT, 9, "bold"), anchor="w").pack(fill="x", pady=(2, 0))
        steps = ("1.  Turn the camera on and put it in pairing mode.\n"
                 "2.  Press Scan. Nearby devices appear below.\n"
                 "3.  Select a device and press Pair to check it can be reached.")
        tk.Label(inner, text=steps, bg=CARD, fg=INK, font=(FONT, 10), justify="left",
                 anchor="w").pack(fill="x", pady=(8, 14))

        bar = tk.Frame(inner, bg=CARD)
        bar.pack(fill="x")
        self.scan_btn = FlatButton(bar, "Scan", self._scan, primary=True)
        self.scan_btn.pack(side="left")
        self.pair_btn = FlatButton(bar, "Pair", self._pair)
        self.pair_btn.pack(side="left", padx=10)
        self.pair_btn.set_enabled(False)

        self.device_list = tk.Listbox(inner, height=6, font=(FONT, 10), bg=BG, fg=INK, bd=0,
                                      highlightthickness=0, activestyle="none",
                                      selectbackground=LIME, selectforeground=DK)
        self.device_list.pack(fill="both", expand=True, pady=(14, 10))
        self.device_list.bind("<<ListboxSelect>>", lambda e: self.pair_btn.set_enabled(
            bool(self.device_list.curselection())))
        self.devices = []

        self.status = tk.Label(inner, text="Ready to scan.", bg=CARD, fg=SOFT, font=(FONT, 9), anchor="w")
        self.status.pack(fill="x")

    # ---- Bluetooth ------------------------------------------------------
    def _set_status(self, text):
        self._post(lambda: self.status.configure(text=text))

    def _scan(self):
        if not BLE_OK:
            self.status.configure(text="Bluetooth library not found in this build.")
            return
        self.scan_btn.set_enabled(False)
        self.device_list.delete(0, "end")
        self.devices = []
        self._set_status("Scanning for 6 seconds...")

        def worker():
            try:
                found = asyncio.run(BleakScanner.discover(timeout=6.0))
                items = [(d.name or "Unnamed device", d.address) for d in found]
                self._post(lambda: self._scan_done(items))
            except Exception as exc:
                msg = str(exc)
                self._post(lambda: self._scan_failed(msg))

        threading.Thread(target=worker, daemon=True).start()

    def _scan_done(self, items):
        self.scan_btn.set_enabled(True)
        self.devices = items
        for name, addr in items:
            self.device_list.insert("end", f"  {name}    {addr}")
        self.status.configure(text=f"Found {len(items)} device(s)." if items else "No devices found. Check the camera is on.")

    def _scan_failed(self, msg):
        self.scan_btn.set_enabled(True)
        self.status.configure(text=f"Scan failed: {msg}")

    def _pair(self):
        sel = self.device_list.curselection()
        if not sel:
            return
        name, addr = self.devices[sel[0]]
        self.pair_btn.set_enabled(False)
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
            self._post(lambda: (self._set_status(msg), self.pair_btn.set_enabled(True)))

        threading.Thread(target=worker, daemon=True).start()


if __name__ == "__main__":
    _set_taskbar_identity()
    App().mainloop()
