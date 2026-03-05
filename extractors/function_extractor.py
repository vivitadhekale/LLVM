from clang import cindex


class FunctionExtractor:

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

    def _get_parameters(self, node):
        params = []
        for arg in node.get_arguments():
            param_type = arg.type.spelling.strip()
            params.append(param_type)
        return params

    def _get_template_parameters(self, node):
        template_params = []

        for child in node.get_children():

            kind_name = child.kind.name

            # Type template parameter
            if kind_name == "TEMPLATE_TYPE_PARAMETER":
                template_params.append(child.spelling)

            # Non-type template parameter (handle different LLVM versions)
            elif kind_name in [
                "NON_TYPE_TEMPLATE_PARAMETER",
                "TEMPLATE_NON_TYPE_PARAMETER"
            ]:
                template_params.append(child.spelling)

            # Template template parameter (rare but valid)
            elif kind_name == "TEMPLATE_TEMPLATE_PARAMETER":
                template_params.append(child.spelling)

        return template_params

    def _get_concepts(self, node):
        concepts = []

        for child in node.get_children():
            if child.kind.name in [
                "CONCEPT_DECL",
                "TYPE_CONSTRAINT"
            ]:
                concepts.append(child.spelling)

        return concepts

    def _build_overload_signature(self, name, parameters):
        return f"{name}({','.join(parameters)})"

    def extract(self, node, functions):

        if node.kind in [
            cindex.CursorKind.FUNCTION_DECL,
            cindex.CursorKind.CXX_METHOD,
            cindex.CursorKind.FUNCTION_TEMPLATE
        ]:

            if not node.location.file:
                return

            file_path = node.location.file.name
            file_id = self._get_file_id(file_path)

            base_name = self._get_qualified_name(node)
            parameters = self._get_parameters(node)

            # Overload disambiguation
            unique_name = self._build_overload_signature(base_name, parameters)

            template_params = self._get_template_parameters(node)
            concepts = self._get_concepts(node)

            functions.append({
                "file_id": file_id,
                "name": unique_name,
                "return_type": node.result_type.spelling,
                "parameters": ",".join(parameters),
                "template_parameters": ",".join(template_params),
                "concepts": ",".join(concepts),
                "is_template": 1 if node.kind == cindex.CursorKind.FUNCTION_TEMPLATE else 0,
                "line": node.location.line
            })

        for child in node.get_children():
            self.extract(child, functions)

    def analyze(self, translation_unit):
        functions = []
        self.extract(translation_unit.cursor, functions)
        return functions