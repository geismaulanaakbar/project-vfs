import tkinter as tk
from tkinter import ttk

from backend.vfs import VirtualFileSystem

from .actions import FileOperationsController
from .binary_opener import BinaryFileOpener
from .clipboard import ClipboardManager
from .context_menu import FileContextMenu
from .file_list import FileListView
from .sidebar import SidebarTree
from .toolbar import Toolbar
from .transfer_ui import TransferController


class ExplorerApp(tk.Tk):
    """Jendela utama Virtual File Explorer yang menggabungkan komponen dan controller frontend."""

    def __init__(self, vfs: VirtualFileSystem):
        super().__init__()
        self.vfs = vfs
        self.title("Virtual File Explorer")
        self.geometry("900x560")
        self.minsize(640, 400)

        self.cwd = "/"
        self.items = []
        self.search_mode = False
        self.search_query = ""

        self.clipboard = ClipboardManager()
        self.binary_opener = BinaryFileOpener(self, self.vfs)
        self.ops = FileOperationsController(
            self, self.vfs, self.clipboard, binary_opener=self.binary_opener
        )
        self.transfer_ui = TransferController(self, self.vfs)

        self._build_ui()
        self._bind_keys()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.open_folder("/")

    def _build_ui(self):
        self.toolbar = Toolbar(
            self,
            on_up=self.go_up,
            on_new_folder=self.ops.new_folder,
            on_new_file=self.ops.new_file,
            on_search=self.do_search,
            on_import_files=self.transfer_ui.import_files,
            on_import_folder=self.transfer_ui.import_folder,
            on_import_path=self.transfer_ui.import_from_path,
            on_export=self.transfer_ui.export_selected,
        )

        pane = ttk.PanedWindow(self, orient="horizontal")
        pane.pack(fill="both", expand=True)

        self.sidebar = SidebarTree(pane, on_select=self._on_sidebar_select)
        pane.add(self.sidebar, weight=1)

        self.context_menu = FileContextMenu(
            self,
            {
                "open": self.ops.open_selected,
                "export": self.transfer_ui.export_selected,
                "rename": self.ops.rename,
                "copy": lambda: self.ops.set_clip("copy"),
                "cut": lambda: self.ops.set_clip("cut"),
                "paste": self.ops.paste,
                "delete": self.ops.delete,
            },
        )
        self.file_list = FileListView(
            pane,
            on_open=self.ops.open_selected,
            on_context_menu=self.context_menu.popup,
        )
        pane.add(self.file_list, weight=4)

        self.status = tk.StringVar()
        ttk.Label(
            self,
            textvariable=self.status,
            anchor="w",
            padding=(8, 3),
            relief="sunken",
        ).pack(fill="x", side="bottom")

    def _bind_keys(self):
        self.bind("<Escape>", lambda _e: self.open_folder(self.cwd) if self.search_mode else None)
        self.bind("<F2>", lambda _e: self.ops.rename())
        self.bind("<Delete>", lambda _e: self.ops.delete())
        self.bind(
            "<BackSpace>",
            lambda _e: self.go_up() if self.focus_get() is self.file_list.tree else None,
        )
        self.bind("<Control-c>", lambda _e: self.ops.set_clip("copy"))
        self.bind("<Control-x>", lambda _e: self.ops.set_clip("cut"))
        self.bind("<Control-v>", lambda _e: self.ops.paste())

    def selected_item(self):
        return self.file_list.selected_item()

    def open_folder(self, path):
        self.cwd = path
        self.search_mode = False
        self.search_query = ""
        self.toolbar.clear_search()
        self.items = self.vfs.list_dir(path)
        self.refresh()

    def refresh_current_view(self):
        if self.search_mode:
            self.do_search()
        else:
            self.open_folder(self.cwd)

    def refresh(self):
        self.toolbar.set_path(
            f'Hasil pencarian: "{self.search_query}"' if self.search_mode else self.cwd
        )
        self.toolbar.set_up_enabled(not (self.cwd == "/" and not self.search_mode))
        self.file_list.populate(self.items, search_mode=self.search_mode)
        self.sidebar.refresh(self.vfs.tree(), self.cwd)
        self.status.set(f"{len(self.items)} item{self.clipboard.status_text()}")

    def _on_sidebar_select(self, path):
        if path != self.cwd or self.search_mode:
            self.open_folder(path)

    def go_up(self):
        if self.search_mode:
            self.open_folder(self.cwd)
            return
        parent = "/".join(self.cwd.split("/")[:-1]) or "/"
        self.open_folder(parent)

    def do_search(self):
        query = self.toolbar.get_search_query()
        if not query:
            if self.search_mode:
                self.open_folder(self.cwd)
            return
        self.search_query = query
        self.items = self.vfs.search(query, preferred_dir=self.cwd)
        self.search_mode = True
        self.refresh()

    def _on_close(self):
        self.binary_opener.cleanup()
        self.destroy()
