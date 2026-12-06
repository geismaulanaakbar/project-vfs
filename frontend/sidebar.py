from tkinter import ttk


class SidebarTree(ttk.Frame):
    """Panel sidebar yang menampilkan pohon struktur folder VFS."""

    def __init__(self, master, on_select):
        super().__init__(master)
        self.on_select = on_select
        self.tree_paths = {}
        self._syncing = False
        self._sync_after_id = None

        self.tree = ttk.Treeview(self, show="tree", selectmode="browse")
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._handle_select)
        self.tree.bind("<ButtonRelease-1>", self._handle_click)

    def refresh(self, tree_data, cwd):
        self._syncing = True
        if self._sync_after_id is not None:
            self.tree.after_cancel(self._sync_after_id)

        self.tree.delete(*self.tree.get_children())
        self.tree_paths.clear()

        def add(node, parent):
            iid = self.tree.insert(parent, "end", text="📁 " + node["name"], open=True)
            self.tree_paths[iid] = node["path"]
            if node["path"] == cwd:
                self.tree.selection_set(iid)
            for child in node["children"]:
                add(child, iid)

        add(tree_data, "")
        self._sync_after_id = self.tree.after_idle(self._end_sync)

    def _end_sync(self):
        self._syncing = False
        self._sync_after_id = None

    def _handle_select(self, _event):
        if self._syncing:
            return
        sel = self.tree.selection()
        if sel:
            path = self.tree_paths.get(sel[0])
            if path is not None:
                self.on_select(path)

    def _handle_click(self, event):
        if self._syncing:
            return
        row = self.tree.identify_row(event.y)
        if row:
            path = self.tree_paths.get(row)
            if path is not None:
                self.on_select(path)
