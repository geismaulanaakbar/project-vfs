import tkinter as tk
from tkinter import ttk


class Toolbar(ttk.Frame):
    """Toolbar navigasi, pembuatan item, pencarian, dan tombol import/export."""

    def __init__(
        self,
        master,
        on_up,
        on_new_folder,
        on_new_file,
        on_search,
        on_import_files,
        on_import_folder,
        on_import_path,
        on_export,
    ):
        super().__init__(master)
        self.pack(fill="x")
        self._on_search = on_search
        self._last_query = ""

        bar = ttk.Frame(self, padding=5)
        bar.pack(fill="x")

        self.btn_up = ttk.Button(bar, text="⬆ Up", width=7, command=on_up)
        self.btn_up.pack(side="left")

        self.path_var = tk.StringVar()
        ttk.Entry(bar, textvariable=self.path_var, state="readonly").pack(
            side="left", fill="x", expand=True, padx=6
        )
        ttk.Button(bar, text="📁 Folder Baru", command=on_new_folder).pack(side="left", padx=2)
        ttk.Button(bar, text="📄 File Baru", command=on_new_file).pack(side="left", padx=2)

        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(bar, textvariable=self.search_var, width=20)
        search_entry.pack(side="left", padx=(8, 2))
        search_entry.bind("<Return>", lambda _e: self._trigger_search())
        search_entry.bind("<KeyRelease>", self._on_key_release)
        ttk.Button(bar, text="Cari", command=self._trigger_search).pack(side="left")
        ttk.Button(bar, text="✕", width=3, command=self._reset_search).pack(
            side="left", padx=(2, 0)
        )

        bar2 = ttk.Frame(self, padding=(5, 0, 5, 5))
        bar2.pack(fill="x")
        ttk.Button(bar2, text="⬇ Import File dari Laptop", command=on_import_files).pack(
            side="left", padx=2
        )
        ttk.Button(bar2, text="⬇ Import Folder dari Laptop", command=on_import_folder).pack(
            side="left", padx=2
        )
        ttk.Button(bar2, text="📋 Import dari Path", command=on_import_path).pack(
            side="left", padx=2
        )
        ttk.Button(bar2, text="⬆ Export ke Laptop", command=on_export).pack(
            side="left", padx=2
        )

    def _trigger_search(self):
        self._last_query = self.get_search_query()
        self._on_search()

    def _on_key_release(self, _event):
        current = self.get_search_query()
        if current != self._last_query:
            self._last_query = current
            self._on_search()

    def _reset_search(self):
        self.clear_search()
        self._on_search()

    def set_path(self, text):
        self.path_var.set(text)

    def set_up_enabled(self, enabled):
        self.btn_up.state(["!disabled"] if enabled else ["disabled"])

    def get_search_query(self):
        return self.search_var.get().strip()

    def clear_search(self):
        self._last_query = ""
        self.search_var.set("")
