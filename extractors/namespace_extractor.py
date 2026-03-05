from clang import cindex


class NamespaceExtractor:

    def _get_full_namespace(self, node):
        names = []
        current = node

        while current and current.kind != cindex.CursorKind.TRANSLATION_UNIT:
            if current.kind == cindex.CursorKind.NAMESPACE:
                names.append(current.spelling)
            current = current.semantic_parent

        names.reverse()
        return "::".join(names)

    def extract(self, node, namespaces):

        if node.kind == cindex.CursorKind.NAMESPACE:
            namespaces.append(self._get_full_namespace(node))

        for child in node.get_children():
            self.extract(child, namespaces)

    def analyze(self, translation_unit):
        namespaces = []
        self.extract(translation_unit.cursor, namespaces)
        return namespaces