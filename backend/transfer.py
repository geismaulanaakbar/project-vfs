import base64
import os

from .exceptions import VFSError
from .node import Node


MAX_FILE_BYTES = 20 * 1024 * 1024
BINARY_EXTENSIONS = {
    ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".ico",
    ".docx", ".pptx", ".xlsx", ".zip", ".rar", ".7z",
}


class HostTransferService:
    """Menangani import dan export file/folder antara sistem host (laptop) dan VFS."""

    def __init__(self, max_file_bytes=MAX_FILE_BYTES):
        self.max_file_bytes = max_file_bytes

    def _unique_name(self, folder, name):
        """Kalau nama sudah ada, jadi 'nama (1).ext', 'nama (2).ext', dst."""
        if name not in folder.children:
            return name
        base, ext = os.path.splitext(name)
        index = 1
        while f"{base} ({index}){ext}" in folder.children:
            index += 1
        return f"{base} ({index}){ext}"

    def _import_file_node(self, real_path, folder):
        if os.path.getsize(real_path) > self.max_file_bytes:
            raise VFSError("terlalu besar (maks 20 MB)")
        with open(real_path, "rb") as f:
            data = f.read()
        ext = os.path.splitext(real_path)[1].lower()
        if ext in BINARY_EXTENSIONS or b"\x00" in data:
            content, binary = base64.b64encode(data).decode("ascii"), True
        else:
            try:
                content, binary = data.decode("utf-8"), False
            except UnicodeDecodeError:
                content, binary = base64.b64encode(data).decode("ascii"), True
        name = self._unique_name(folder, os.path.basename(real_path))
        folder.children[name] = Node(name, False, content, folder, binary)

    def _import_dir(self, real_dir, parent):
        name = self._unique_name(parent, os.path.basename(os.path.normpath(real_dir)) or "folder")
        node = Node(name, True, parent=parent)
        parent.children[name] = node
        count, skipped = 0, []
        for entry in sorted(os.listdir(real_dir)):
            path = os.path.join(real_dir, entry)
            try:
                if os.path.islink(path):
                    skipped.append(f"{entry}: symlink dilewati")
                elif os.path.isdir(path):
                    sub_count, sub_skipped = self._import_dir(path, node)
                    count += sub_count
                    skipped += sub_skipped
                else:
                    self._import_file_node(path, node)
                    count += 1
            except (VFSError, OSError) as e:
                skipped.append(f"{entry}: {e}")
        return count, skipped

    def import_paths(self, real_paths, target_folder):
        """Masukkan file/folder asli dari laptop ke folder VFS `target_folder`.
        Return (jumlah file masuk, daftar yang dilewati)."""
        count, skipped = 0, []
        for path in real_paths:
            try:
                if os.path.isdir(path):
                    sub_count, sub_skipped = self._import_dir(path, target_folder)
                    count += sub_count
                    skipped += sub_skipped
                else:
                    self._import_file_node(path, target_folder)
                    count += 1
            except (VFSError, OSError) as e:
                skipped.append(f"{os.path.basename(path)}: {e}")
        target_folder.touch()
        return count, skipped

    def export_node(self, node, real_dest_dir):
        """Tulis file/folder VFS ke folder asli di laptop."""
        if node.parent is None:
            raise VFSError("Root tidak bisa diexport")

        def write(current, target):
            out = os.path.join(target, current.name)
            if current.is_dir:
                os.makedirs(out, exist_ok=True)
                for child in current.children.values():
                    write(child, out)
            else:
                data = (
                    base64.b64decode(current.content)
                    if current.binary
                    else current.content.encode("utf-8")
                )
                with open(out, "wb") as f:
                    f.write(data)

        try:
            write(node, real_dest_dir)
        except OSError as e:
            raise VFSError(f"Gagal menulis ke laptop: {e}")
        return os.path.join(real_dest_dir, node.name)
