import io
import tkinter as tk
from tkinter import ttk

from .utils import fmt_size

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = None
    ImageTk = None


class ImageViewerDialog(tk.Toplevel):
    """Jendela pratinjau gambar langsung di dalam aplikasi."""

    def __init__(self, master, item, data_bytes, on_open_external):
        super().__init__(master)
        self.title(item["path"])
        self.geometry("760x560")
        self.minsize(420, 320)

        self._on_open_external = on_open_external
        self._photo = None
        self._pil_image = None
        self._load_image(data_bytes)

        bottom = ttk.Frame(self)
        bottom.pack(side="bottom", fill="x", padx=8, pady=(0, 8))

        info_text = self._build_info(item, len(data_bytes))
        ttk.Label(bottom, text=info_text).pack(side="left")
        ttk.Button(bottom, text="Tutup", command=self.destroy).pack(side="right")
        ttk.Button(
            bottom,
            text="Buka di Aplikasi Laptop",
            command=self._open_external,
        ).pack(side="right", padx=6)

        self._canvas = tk.Label(self, anchor="center", bg="#1e1e1e")
        self._canvas.pack(fill="both", expand=True, padx=8, pady=8)

        if self._pil_image is not None:
            self._render_pil(740, 500)
            self._canvas.bind("<Configure>", self._on_resize)
        else:
            self._canvas.configure(image=self._photo)

        self.bind("<Escape>", lambda _e: self.destroy())

    def _load_image(self, data_bytes):
        if Image is not None and ImageTk is not None:
            img = Image.open(io.BytesIO(data_bytes))
            img.load()
            self._pil_image = img
        else:
            self._photo = tk.PhotoImage(data=data_bytes)

    def _build_info(self, item, byte_count):
        if self._pil_image is not None:
            w, h = self._pil_image.size
            return f"{item['name']} • {w}x{h} px • {fmt_size(byte_count)}"
        return f"{item['name']} • {fmt_size(byte_count)}"

    def _render_pil(self, max_w, max_h):
        if self._pil_image is None or max_w < 20 or max_h < 20:
            return
        src_w, src_h = self._pil_image.size
        scale = min(max_w / src_w, max_h / src_h, 1.0)
        target_w = max(1, int(src_w * scale))
        target_h = max(1, int(src_h * scale))
        resized = (
            self._pil_image
            if (target_w == src_w and target_h == src_h)
            else self._pil_image.resize((target_w, target_h), Image.Resampling.LANCZOS)
        )
        self._photo = ImageTk.PhotoImage(resized)
        self._canvas.configure(image=self._photo)

    def _on_resize(self, event):
        self._render_pil(event.width - 12, event.height - 12)

    def _open_external(self):
        self._on_open_external()
