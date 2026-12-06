class ClipboardManager:
    """Mengelola state clipboard copy/cut pada frontend."""

    def __init__(self):
        self._entry = None

    def set(self, mode, item):
        self._entry = (mode, item["path"], item["name"])

    def get(self):
        return self._entry

    def clear(self):
        self._entry = None

    def is_empty(self):
        return self._entry is None

    def status_text(self):
        if not self._entry:
            return ""
        mode, _path, name = self._entry
        return f" • clipboard: {mode} {name}"
