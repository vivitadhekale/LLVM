from clang import cindex


class InheritanceExtractor:

    def extract(self, node, inheritance):

        if node.kind == cindex.CursorKind.CLASS_DECL:
            class_name = node.spelling

            for child in node.get_children():
                if child.kind == cindex.CursorKind.CXX_BASE_SPECIFIER:
                    inheritance.append({
                        "child": class_name,
                        "parent": child.type.spelling
                    })

        for child in node.get_children():
            self.extract(child, inheritance)

    def analyze(self, translation_unit):
        inheritance = []
        self.extract(translation_unit.cursor, inheritance)
        return inheritance