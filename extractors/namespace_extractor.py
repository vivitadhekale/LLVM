from clang import cindex


class NamespaceExtractor:

    def extract(self, node, namespaces):

        if node.kind == cindex.CursorKind.NAMESPACE:
            namespaces.append(node.spelling)

        for child in node.get_children():
            self.extract(child, namespaces)

    def analyze(self, translation_unit):
        namespaces = []
        self.extract(translation_unit.cursor, namespaces)
        return namespaces