# extractors/include_extractor.py

from clang.cindex import CursorKind


class IncludeExtractor:
    def __init__(self, repo_id, db_manager):
        self.repo_id = repo_id
        self.db = db_manager
        self.files_cache = {}  # path -> file_id

    def _get_or_create_file(self, file_path):
        """
        Insert file if not exists and return file_id
        """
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

    def analyze(self, translation_unit):
        """
        Traverse AST and extract include dependencies
        """
        include_edges = []

        for cursor in translation_unit.cursor.walk_preorder():

            if cursor.kind == CursorKind.INCLUSION_DIRECTIVE:

                source_file = cursor.location.file
                included_file = cursor.get_included_file()

                if not source_file or not included_file:
                    continue

                source_path = source_file.name
                target_path = included_file.name

                # Insert both files
                source_id = self._get_or_create_file(source_path)
                target_id = self._get_or_create_file(target_path)

                if source_id and target_id:

                    include_type = "system" if cursor.is_in_system_header() else "user"

                    include_edges.append({
                        "source_file_id": source_id,
                        "target_file_id": target_id,
                        "include_type": include_type
                    })

        # Bulk insert include edges
        if include_edges:
            self.db.insert_many("file_includes", self.repo_id, include_edges)