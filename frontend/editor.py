import tkinter as tk
from tkinter import messagebox, ttk


class TextEditorDialog(tk.Toplevel):
    """Jendela editor teks sederhana untuk membaca dan mengedit file VFS."""

    def __init__(self, master, path, content, on_save):
        super().__init__(master)
        self._path = path
        self._on_save = on_save
        self._saved_content = content

        self.title(path)
        self.geometry("560x400")
        self.minsize(360, 240)

        row = ttk.Frame(self)
        row.pack(side="bottom", fill="x", padx=6, pady=(0, 6))
        ttk.Button(row, text="Simpan (Ctrl+S)", command=self._save).pack(side="right")
        ttk.Button(row, text="Tutup", command=self._close).pack(side="right", padx=6)

        self.text = tk.Text(self, wrap="word", undo=True, font=("Consolas", 11))
        self.text.insert("1.0", content)
        self.text.edit_modified(False)
        self.text.pack(fill="both", expand=True, padx=6, pady=6)
        self.text.focus_set()

        self.text.bind("<<Modified>>", self._on_modified)
        self.bind("<Control-s>", self._on_ctrl_s)
        self.bind("<Control-S>", self._on_ctrl_s)
        self.protocol("WM_DELETE_WINDOW", self._close)

    def _current_content(self):
        return self.text.get("1.0", "end-1c")

    def _has_unsaved_changes(self):
        return self._current_content() != self._saved_content

    def _on_modified(self, _event=None):
        self.text.edit_modified(False)
        prefix = "* " if self._has_unsaved_changes() else ""
        self.title(f"{prefix}{self._path}")

    def _on_ctrl_s(self, _event=None):
        self._save()
        return "break"

    def _save(self):
        content = self._current_content()
        if self._on_save(self._path, content):
            self._saved_content = content
            self.destroy()
            return True
        return False

    def _close(self):
        if self._has_unsaved_changes():
            choice = messagebox.askyesnocancel(
                "Simpan Perubahan",
                f'Simpan perubahan ke "{self._path}" sebelum menutup?',
                parent=self,
            )
            if choice is None:
                return
            if choice:
                self._save()
                return
        self.destroy()
