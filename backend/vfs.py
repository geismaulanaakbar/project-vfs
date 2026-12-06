import base64

from .exceptions import VFSError
from .node import Node
from .search import SearchService
from .storage import VFSStorage
from .transfer import HostTransferService


class VirtualFileSystem:
    """Layanan utama Virtual File System untuk operasi file, folder, pencarian, dan tree."""

    def __init__(
        self,
        save_file=None,
        storage=None,
        transfer_service=None,
        search_service=None,
    ):
        self.storage = storage or VFSStorage(save_file)
        self.save_file = self.storage.save_file
        self.transfer = transfer_service or HostTransferService()
        self.search_service = search_service or SearchService()
        self.root = Node("", True)
        if self.storage.exists():
            self.load()
        else:
            self._seed()

    def _split(self, path):
        return [p for p in path.strip().split("/") if p]

    def _get(self, path):
        node = self.root
        for part in self._split(path):
            if not node.is_dir or part not in node.children:
                raise VFSError(f"Path tidak ditemukan: {path}")
            node = node.children[part]
        return node

    def _valid_name(self, name):
        if not name or name in (".", "..") or "/" in name:
            raise VFSError("Nama tidak valid (tidak boleh kosong atau mengandung '/')")

    def _folder(self, path):
        node = self._get(path)
        if not node.is_dir:
            raise VFSError(f"{path} bukan folder")
        return node

    def _is_inside(self, node, target):
        while target is not None:
            if target is node:
                return True
            target = target.parent
        return False

    def _seed(self):
        self.mkdir("/", "Documents")
        self.mkdir("/", "Pictures")
        self.mkdir("/", "Downloads")
        self.create_file("/Documents", "catatan.txt", "Halo, ini file pertama di VFS!")
        self.create_file("/", "readme.txt", "Selamat datang di Virtual File Explorer.")
        self.save()

    def list_dir(self, path="/"):
        folder = self._folder(path)
        items = [c.info() for c in folder.children.values()]
        items.sort(key=lambda i: (i["type"] != "folder", i["name"].lower()))
        return items

    def mkdir(self, path, name):
        self._valid_name(name)
        folder = self._folder(path)
        if name in folder.children:
            raise VFSError(f"'{name}' sudah ada")
        folder.children[name] = Node(name, True, parent=folder)
        folder.touch()
        self.save()

    def create_file(self, path, name, content=""):
        self._valid_name(name)
        folder = self._folder(path)
        if name in folder.children:
            raise VFSError(f"'{name}' sudah ada")
        folder.children[name] = Node(name, False, content, folder)
        folder.touch()
        self.save()

    def is_binary(self, path):
        node = self._get(path)
        if node.is_dir:
            raise VFSError("Path adalah folder")
        return node.binary

    def read_binary(self, path):
        node = self._get(path)
        if node.is_dir:
            raise VFSError("Tidak bisa membaca folder sebagai file")
        if node.binary:
            return base64.b64decode(node.content)
        return node.content.encode("utf-8")

    def read_file(self, path):
        node = self._get(path)
        if node.is_dir:
            raise VFSError("Tidak bisa membaca folder sebagai file")
        if node.binary:
            raise VFSError(
                "File biner (gambar/PDF/dll) tidak bisa dibuka di editor teks.\n"
                "Gunakan Export untuk membukanya di laptop."
            )
        return node.content

    def write_file(self, path, content):
        node = self._get(path)
        if node.is_dir or node.binary:
            raise VFSError("Tidak bisa menulis ke folder / file biner")
        node.content = content
        node.touch()
        self.save()

    def delete(self, path):
        node = self._get(path)
        if node.parent is None:
            raise VFSError("Root tidak bisa dihapus")
        del node.parent.children[node.name]
        node.parent.touch()
        self.save()

    def rename(self, path, new_name):
        self._valid_name(new_name)
        node = self._get(path)
        if node.parent is None:
            raise VFSError("Root tidak bisa di-rename")
        if new_name in node.parent.children:
            raise VFSError(f"'{new_name}' sudah ada")
        del node.parent.children[node.name]
        node.name = new_name
        node.parent.children[new_name] = node
        node.touch()
        self.save()

    def move(self, src, dest_folder):
        node, dest = self._get(src), self._folder(dest_folder)
        if node.parent is None:
            raise VFSError("Root tidak bisa dipindah")
        if self._is_inside(node, dest):
            raise VFSError("Tidak bisa memindah folder ke dalam dirinya sendiri")
        if node.name in dest.children:
            raise VFSError(f"'{node.name}' sudah ada di tujuan")
        del node.parent.children[node.name]
        node.parent, dest.children[node.name] = dest, node
        node.touch()
        self.save()

    def copy(self, src, dest_folder):
        node, dest = self._get(src), self._folder(dest_folder)
        if node.name in dest.children:
            raise VFSError(f"'{node.name}' sudah ada di tujuan")
        if node.is_dir and self._is_inside(node, dest):
            raise VFSError("Tidak bisa menyalin folder ke dalam dirinya sendiri")
        clone = Node.from_dict(node.to_dict(), dest)
        dest.children[clone.name] = clone
        dest.touch()
        self.save()

    def import_paths(self, real_paths, dest="/"):
        """Masukkan file/folder asli dari laptop ke folder VFS `dest`.
        Return (jumlah file masuk, daftar yang dilewati)."""
        folder = self._folder(dest)
        count, skipped = self.transfer.import_paths(real_paths, folder)
        self.save()
        return count, skipped

    def export(self, path, real_dest_dir):
        """Tulis file/folder VFS ke folder asli di laptop."""
        node = self._get(path)
        return self.transfer.export_node(node, real_dest_dir)

    def search(self, keyword, preferred_dir="/"):
        return self.search_service.search(
            self.root, keyword, preferred_dir=preferred_dir
        )

    def tree(self):
        """Kembalikan struktur folder saja (untuk sidebar)."""
        def build(node):
            return {
                "name": node.name or "Root",
                "path": node.path(),
                "children": [
                    build(c)
                    for c in sorted(node.children.values(), key=lambda x: x.name.lower())
                    if c.is_dir
                ],
            }

        return build(self.root)

    def save(self):
        self.storage.save(self.root)

    def load(self):
        self.root = self.storage.load()
