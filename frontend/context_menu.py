import tkinter as tk


class FileContextMenu(tk.Menu):
    """Menu klik kanan untuk operasi file dan folder."""

    def __init__(self, master, callbacks):
        super().__init__(master, tearoff=0)
        self.add_command(label="Buka", command=callbacks["open"])
        self.add_command(label="Export ke Laptop...", command=callbacks["export"])
        self.add_separator()
        self.add_command(label="Rename (F2)", command=callbacks["rename"])
        self.add_command(label="Copy (Ctrl+C)", command=callbacks["copy"])
        self.add_command(label="Cut (Ctrl+X)", command=callbacks["cut"])
        self.add_command(label="Paste (Ctrl+V)", command=callbacks["paste"])
        self.add_separator()
        self.add_command(label="Hapus (Del)", command=callbacks["delete"])

    def popup(self, x_root, y_root):
        self.tk_popup(x_root, y_root)
