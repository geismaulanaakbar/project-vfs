import json
import os

from .node import Node


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT_DATA_FILE = os.path.join(PROJECT_ROOT, "vfs_data.json")
DATA_DIR_FILE = os.path.join(PROJECT_ROOT, "data", "vfs_data.json")
DEFAULT_DATA_FILE = DATA_DIR_FILE if os.path.exists(DATA_DIR_FILE) else ROOT_DATA_FILE


class VFSStorage:
    """Menangani penyimpanan dan pemuatan struktur VFS ke/dari file JSON."""

    def __init__(self, save_file=None):
        self.save_file = save_file or DEFAULT_DATA_FILE

    def exists(self):
        return os.path.exists(self.save_file)

    def save(self, root_node):
        with open(self.save_file, "w", encoding="utf-8") as f:
            json.dump(root_node.to_dict(), f, indent=2, ensure_ascii=False)

    def load(self):
        with open(self.save_file, "r", encoding="utf-8") as f:
            return Node.from_dict(json.load(f))
