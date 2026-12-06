import os
from tkinter import messagebox, simpledialog

from backend.exceptions import VFSError
from backend.transfer import BINARY_EXTENSIONS

from .binary_opener import BinaryFileOpener, IMAGE_EXTENSIONS
from .editor import TextEditorDialog


class FileOperationsController:
    """Mengelola aksi pengguna untuk file dan folder (buat, edit, rename, hapus, clipboard)."""

    def __init__(self, app, vfs, clipboard, binary_opener=None):
        self.app = app
        self.vfs = vfs
        self.clipboard = clipboard
        self.binary_opener = binary_opener or BinaryFileOpener(app, vfs)

    def run(self, fn, *args):
        """Jalankan operasi VFS; kalau error tampilkan pesan."""
        try:
            fn(*args)
            return True
        except VFSError as e:
            messagebox.showerror("Error", str(e), parent=self.app)
            return False

    def open_selected(self):
        item = self.app.selected_item()
        if not item:
            return
        if item["type"] == "folder":
            self.app.open_folder(item["path"])
            return
        try:
            is_bin = self.vfs.is_binary(item["path"])
        except VFSError as e:
            messagebox.showerror("Error", str(e), parent=self.app)
            return
        ext = os.path.splitext(item["name"])[1].lower()
        if is_bin or ext in BINARY_EXTENSIONS or ext in IMAGE_EXTENSIONS:
            self.binary_opener.open_file(item)
        else:
            self.open_editor(item)

    def open_editor(self, item):
        try:
            content = self.vfs.read_file(item["path"])
        except VFSError as e:
            messagebox.showerror("Error", str(e), parent=self.app)
            return

        def on_save(path, new_content):
            if self.run(self.vfs.write_file, path, new_content):
                self.app.refresh_current_view()
                return True
            return False

        TextEditorDialog(self.app, item["path"], content, on_save)

    def new_folder(self):
        name = simpledialog.askstring("Folder Baru", "Nama folder:", parent=self.app)
        if name and self.run(self.vfs.mkdir, self.app.cwd, name.strip()):
            self.app.open_folder(self.app.cwd)

    def new_file(self):
        name = simpledialog.askstring(
            "File Baru", "Nama file (contoh: tugas.txt):", parent=self.app
        )
        if name:
            clean_name = name.strip()
            if self.run(self.vfs.create_file, self.app.cwd, clean_name, ""):
                self.app.open_folder(self.app.cwd)
                for item in self.app.items:
                    if item["type"] == "file" and item["name"] == clean_name:
                        self.open_editor(item)
                        break

    def rename(self):
        item = self.app.selected_item()
        if not item:
            return
        name = simpledialog.askstring(
            "Rename", "Nama baru:", initialvalue=item["name"], parent=self.app
        )
        if (
            name
            and name.strip() != item["name"]
            and self.run(self.vfs.rename, item["path"], name.strip())
        ):
            self.app.refresh_current_view()

    def delete(self):
        item = self.app.selected_item()
        if not item:
            return
        extra = "\nIsi folder ikut terhapus." if item["type"] == "folder" else ""
        if messagebox.askyesno("Hapus", f'Hapus "{item["name"]}"?{extra}', parent=self.app):
            if self.run(self.vfs.delete, item["path"]):
                self.app.refresh_current_view()

    def set_clip(self, mode):
        item = self.app.selected_item()
        if item:
            self.clipboard.set(mode, item)
            self.app.refresh()

    def paste(self):
        if self.clipboard.is_empty() or self.app.search_mode:
            return
        mode, path, _name = self.clipboard.get()
        fn = self.vfs.copy if mode == "copy" else self.vfs.move
        if self.run(fn, path, self.app.cwd):
            if mode == "cut":
                self.clipboard.clear()
            self.app.open_folder(self.app.cwd)
