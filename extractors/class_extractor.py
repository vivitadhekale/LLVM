from clang import cindex


class ClassExtractor:

    def __init__(self, repo_id, db_manager):
        self.repo_id = repo_id
        self.db = db_manager

    def _get_file_id(self, file_path):
        cursor = self.db.conn.cursor()

        cursor.execute(
            "INSERT OR IGNORE INTO files (repo_id, path) VALUES (?, ?)",
            (self.repo_id, file_path)
        )
        self.db.conn.commit()

        cursor.execute(
            "SELECT id FROM files WHERE repo_id=? AND path=?",
            (self.repo_id, file_path)
        )
        result = cursor.fetchone()
        return result[0] if result else None

    def _get_qualified_name(self, node):
        names = []
        while node and node.kind != cindex.CursorKind.TRANSLATION_UNIT:
            if node.spelling:
                names.append(node.spelling)
            node = node.semantic_parent
        names.reverse()
        return "::".join(names)

    def extract(self, node, classes):

        if node.kind in [
            cindex.CursorKind.CLASS_DECL,
            cindex.CursorKind.STRUCT_DECL,
            cindex.CursorKind.CLASS_TEMPLATE,
            cindex.CursorKind.CLASS_TEMPLATE_PARTIAL_SPECIALIZATION
        ]:

            if not node.location.file:
                return

            file_path = node.location.file.name
            file_id = self._get_file_id(file_path)

            kind = node.kind.name.lower()

            classes.append({
                "file_id": file_id,
                "name": self._get_qualified_name(node),
                "line": node.location.line,
                "kind": kind
            })

        # ENUM detection
        if node.kind == cindex.CursorKind.ENUM_DECL:

            if not node.location.file:
                return

            file_path = node.location.file.name
            file_id = self._get_file_id(file_path)

            classes.append({
                "file_id": file_id,
                "name": self._get_qualified_name(node),
                "line": node.location.line,
                "kind": "enum"
            })

        for child in node.get_children():
            self.extract(child, classes)

    def analyze(self, translation_unit):
        classes = []
        self.extract(translation_unit.cursor, classes)
        return classes