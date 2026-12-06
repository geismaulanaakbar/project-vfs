import os
import shutil
import subprocess
import sys
import tempfile
from tkinter import messagebox

from backend.exceptions import VFSError

from .image_viewer import ImageViewerDialog


IMAGE_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".bmp",
    ".webp",
    ".ico",
    ".tif",
    ".tiff",
}


class BinaryFileOpener:
    """Membuka file biner VFS (preview gambar in-app atau lewat aplikasi default laptop untuk PDF/dll)."""

    def __init__(self, app, vfs):
        self.app = app
        self.vfs = vfs
        self._temp_dirs = []

    def open_file(self, item):
        try:
            data = self.vfs.read_binary(item["path"])
        except VFSError as e:
            messagebox.showerror("Error", str(e), parent=self.app)
            return

        ext = os.path.splitext(item["name"])[1].lower()
        if ext in IMAGE_EXTENSIONS:
            try:
                ImageViewerDialog(
                    self.app,
                    item,
                    data,
                    on_open_external=lambda: self.open_in_system(item, data),
                )
                return
            except Exception:
                pass

        self.open_in_system(item, data)

    def create_temp_file(self, item, data):
        temp_dir = tempfile.mkdtemp(prefix="vfs_open_")
        self._temp_dirs.append(temp_dir)
        out_path = os.path.join(temp_dir, item["name"])
        with open(out_path, "wb") as f:
            f.write(data)
        return out_path

    def open_in_system(self, item, data=None):
        try:
            if data is None:
                data = self.vfs.read_binary(item["path"])
            temp_path = self.create_temp_file(item, data)
            self._launch_path(temp_path)
        except (VFSError, OSError) as e:
            messagebox.showerror(
                "Gagal Membuka File",
                f'Tidak dapat membuka "{item["name"]}":\n{e}\n\n'
                "Anda tetap bisa menggunakan Export ke Laptop.",
                parent=self.app,
            )

    @staticmethod
    def _launch_path(path):
        if sys.platform.startswith("win"):
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])

    def cleanup(self):
        for temp_dir in self._temp_dirs:
            shutil.rmtree(temp_dir, ignore_errors=True)
        self._temp_dirs.clear()
