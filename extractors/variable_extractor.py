from clang import cindex


class VariableExtractor:

    def extract(self, node, variables):

        if node.kind in (
            cindex.CursorKind.VAR_DECL,
            cindex.CursorKind.FIELD_DECL
        ):

            name = node.spelling
            var_type = node.type.spelling
            line = node.location.line

            scope = self._get_scope(node)

            # static check
            is_static = 1 if node.storage_class == cindex.StorageClass.STATIC else 0

            # const qualification
            is_const = 1 if node.type.is_const_qualified() else 0

            # access specifier (only meaningful for FIELD_DECL)
            if node.kind == cindex.CursorKind.FIELD_DECL:
                if node.access_specifier.name == "INVALID":
                    access = "private"
                else:
                    access = node.access_specifier.name.lower()
            else:
                access = None  # global/local variables don’t have access specifiers

            variables.append({
                "name": name,
                "type": var_type,
                "line": line,
                "scope": scope,
                "is_static": is_static,
                "is_const": is_const,
                "access": access
            })

        for child in node.get_children():
            self.extract(child, variables)

    def analyze(self, translation_unit):
        variables = []
        self.extract(translation_unit.cursor, variables)
        return variables

    def _get_scope(self, node):
        scope = []
        parent = node.semantic_parent

        while parent and parent.kind != cindex.CursorKind.TRANSLATION_UNIT:
            if parent.spelling:
                scope.append(parent.spelling)
            parent = parent.semantic_parent

        scope.reverse()
        return "::".join(scope)