from tkinter import ttk

from .utils import fmt_size


class FileListView(ttk.Frame):
    """Panel daftar isi folder atau hasil pencarian."""

    def __init__(self, master, on_open, on_context_menu):
        super().__init__(master)
        self.items = []
        self._on_context_menu = on_context_menu

        cols = ("type", "size", "modified")
        self.tree = ttk.Treeview(self, columns=cols, selectmode="browse")
        self.tree.heading("#0", text="Nama")
        self.tree.heading("type", text="Tipe")
        self.tree.heading("size", text="Ukuran")
        self.tree.heading("modified", text="Diubah")
        self.tree.column("#0", width=260)
        self.tree.column("type", width=70, anchor="center")
        self.tree.column("size", width=80, anchor="e")
        self.tree.column("modified", width=140)

        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<Double-1>", lambda _e: on_open())
        self.tree.bind("<Button-3>", self._handle_context_menu)
        self.tree.bind("<Button-2>", self._handle_context_menu)

    def populate(self, items, search_mode=False):
        self.items = items
        self.tree.delete(*self.tree.get_children())
        for index, item in enumerate(items):
            icon = "📁" if item["type"] == "folder" else "📄"
            name = f"{icon} {item['name']}"
            if search_mode:
                name += f"   ({item['path']})"
            self.tree.insert(
                "",
                "end",
                iid=str(index),
                text=name,
                values=(item["type"], fmt_size(item["size"]), item["modified"]),
            )

    def selected_item(self):
        sel = self.tree.selection()
        return self.items[int(sel[0])] if sel else None

    def _handle_context_menu(self, event):
        row = self.tree.identify_row(event.y)
        if row:
            self.tree.selection_set(row)
        self._on_context_menu(event.x_root, event.y_root)
