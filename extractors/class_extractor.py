from clang import cindex


class ClassExtractor:

    def extract(self, node, classes):
        if node.kind == cindex.CursorKind.CLASS_DECL:
            classes.append({
                "name": node.spelling,
                "line": node.location.line
            })

        for child in node.get_children():
            self.extract(child, classes)

    def analyze(self, translation_unit):
        classes = []
        self.extract(translation_unit.cursor, classes)
        return classes