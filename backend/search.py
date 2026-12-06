import fnmatch
import re


class SearchService:
    """Layanan pencarian file dan folder berdasarkan nama, path, wildcard, dan isi teks."""

    @staticmethod
    def _normalize(text):
        return re.sub(r"[_\-/\\]+", " ", text.lower())

    @classmethod
    def _score_node(cls, node, raw_query, tokens, has_wildcard):
        name_lower = node.name.lower()
        path_lower = node.path().lower()

        if has_wildcard:
            if fnmatch.fnmatch(name_lower, raw_query) or fnmatch.fnmatch(path_lower, raw_query):
                return 1
            return None

        if raw_query == name_lower:
            return 0
        if name_lower.startswith(raw_query):
            return 1
        if raw_query in name_lower:
            return 2

        norm_name = cls._normalize(node.name)
        if tokens and all(tok in name_lower or tok in norm_name for tok in tokens):
            return 3

        norm_path = cls._normalize(path_lower)
        if raw_query in path_lower or (
            tokens and all(tok in path_lower or tok in norm_path for tok in tokens)
        ):
            return 4

        if not node.is_dir and not node.binary:
            content_lower = node.content.lower()
            if raw_query in content_lower or (
                tokens and all(tok in content_lower for tok in tokens)
            ):
                return 5

        return None

    def search(self, root_node, keyword, preferred_dir="/"):
        raw_query = keyword.strip().lower()
        if not raw_query:
            return []

        has_wildcard = any(ch in raw_query for ch in ("*", "?"))
        tokens = [t for t in re.split(r"\s+", self._normalize(raw_query)) if t]
        prefix = "" if preferred_dir == "/" else preferred_dir.rstrip("/") + "/"

        matches = []

        def walk(node):
            for child in node.children.values():
                score = self._score_node(child, raw_query, tokens, has_wildcard)
                if score is not None:
                    info = child.info()
                    in_preferred = (
                        0
                        if preferred_dir == "/"
                        or info["path"].startswith(prefix)
                        else 1
                    )
                    matches.append((score, in_preferred, info))
                if child.is_dir:
                    walk(child)

        walk(root_node)
        matches.sort(
            key=lambda item: (
                item[0],
                item[1],
                item[2]["type"] != "folder",
                item[2]["name"].lower(),
            )
        )
        return [info for _score, _pref, info in matches]
