import os
from tkinter import filedialog, messagebox, simpledialog

from backend.exceptions import VFSError


class TransferController:
    """Mengelola antarmuka import dan export antara laptop dan VFS."""

    def __init__(self, app, vfs):
        self.app = app
        self.vfs = vfs
        self._last_import_dir = os.path.expanduser("~")

    def _report(self, title, count, skipped):
        msg = f"{count} file berhasil diimport."
        if skipped:
            msg += f"\n\nDilewati ({len(skipped)}):\n" + "\n".join(skipped[:10])
            if len(skipped) > 10:
                msg += f"\n... dan {len(skipped) - 10} lainnya"
        messagebox.showinfo(title, msg, parent=self.app)

    @staticmethod
    def parse_paths_text(raw_text):
        """Parse input path (mendukung tanda kutip dari Copy as Path & multi-baris)."""
        paths = []
        for line in raw_text.splitlines():
            cleaned = line.strip().strip('"').strip("'")
            if cleaned:
                paths.append(os.path.normpath(cleaned))
        return paths

    def import_files(self):
        paths = filedialog.askopenfilenames(
            title="Pilih file dari laptop",
            initialdir=self._last_import_dir,
            parent=self.app,
        )
        if isinstance(paths, str):
            paths = self.app.tk.splitlist(paths) if paths else ()
        if paths:
            self._last_import_dir = os.path.dirname(paths[0]) or self._last_import_dir
            self._do_import(paths)

    def import_folder(self):
        path = filedialog.askdirectory(
            title="Pilih folder dari laptop",
            initialdir=self._last_import_dir,
            parent=self.app,
        )
        if path:
            self._last_import_dir = os.path.dirname(path) or self._last_import_dir
            self._do_import([path])

    def import_from_path(self):
        raw = simpledialog.askstring(
            "Import dari Path",
            "Tempel path file/folder dari laptop\n"
            "(di File Explorer klik kanan file -> Copy as path / Ctrl+Shift+C):",
            parent=self.app,
        )
        if not raw:
            return
        paths = self.parse_paths_text(raw)
        missing = [p for p in paths if not os.path.exists(p)]
        if missing:
            messagebox.showerror(
                "Path tidak ditemukan",
                "File/folder berikut tidak ditemukan di laptop:\n" + "\n".join(missing),
                parent=self.app,
            )
            return
        if paths:
            self._last_import_dir = os.path.dirname(paths[0]) or self._last_import_dir
            self._do_import(paths)

    def _do_import(self, paths):
        target = self.app.cwd
        self.app.config(cursor="watch")
        self.app.update_idletasks()
        try:
            count, skipped = self.vfs.import_paths(paths, target)
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.app)
            return
        finally:
            self.app.config(cursor="")
        self.app.open_folder(target)
        self._report("Import selesai", count, skipped)

    def export_selected(self):
        item = self.app.selected_item()
        if not item:
            messagebox.showinfo(
                "Export", "Pilih dulu file/folder yang mau diexport.", parent=self.app
            )
            return
        dest = filedialog.askdirectory(
            title="Simpan ke folder mana di laptop?", parent=self.app
        )
        if not dest:
            return
        if os.path.exists(os.path.join(dest, item["name"])) and not messagebox.askyesno(
            "Timpa?",
            f'"{item["name"]}" sudah ada di folder itu. Timpa?',
            parent=self.app,
        ):
            return
        try:
            out = self.vfs.export(item["path"], dest)
            messagebox.showinfo("Export selesai", f"Tersimpan di:\n{out}", parent=self.app)
        except (VFSError, Exception) as e:
            messagebox.showerror("Error", str(e), parent=self.app)
