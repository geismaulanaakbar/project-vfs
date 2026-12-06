import base64
from datetime import datetime


class Node:
    """Representasi node file atau folder di dalam Virtual File System."""

    def __init__(self, name, is_dir, content="", parent=None, binary=False):
        self.name = name
        self.is_dir = is_dir
        self.content = content            # isi file (teks, atau base64 kalau binary)
        self.binary = binary              # True untuk gambar/PDF/dll
        self.children = {}                # anak-anak (kalau folder)
        self.parent = parent
        self.created = self.modified = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def touch(self):
        self.modified = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def path(self):
        if self.parent is None:
            return "/"
        parts, node = [], self
        while node.parent is not None:
            parts.append(node.name)
            node = node.parent
        return "/" + "/".join(reversed(parts))

    def size(self):
        if not self.is_dir:
            if self.binary:
                return len(base64.b64decode(self.content))
            return len(self.content.encode("utf-8"))
        return sum(c.size() for c in self.children.values())

    def info(self):
        return {
            "name": self.name,
            "path": self.path(),
            "type": "folder" if self.is_dir else "file",
            "size": self.size(),
            "created": self.created,
            "modified": self.modified,
        }

    def to_dict(self):
        data = {
            "name": self.name,
            "is_dir": self.is_dir,
            "created": self.created,
            "modified": self.modified,
        }
        if self.is_dir:
            data["children"] = [c.to_dict() for c in self.children.values()]
        else:
            data["content"] = self.content
            data["binary"] = self.binary
        return data

    @staticmethod
    def from_dict(data, parent=None):
        node = Node(
            data["name"],
            data["is_dir"],
            data.get("content", ""),
            parent,
            data.get("binary", False),
        )
        node.created = data["created"]
        node.modified = data["modified"]
        for child_data in data.get("children", []):
            child = Node.from_dict(child_data, node)
            node.children[child.name] = child
        return node
