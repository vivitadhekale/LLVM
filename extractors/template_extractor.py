from clang import cindex


class TemplateExtractor:

    def extract(self, node, templates):

        if node.kind in [
            cindex.CursorKind.CLASS_TEMPLATE,
            cindex.CursorKind.FUNCTION_TEMPLATE
        ]:
            templates.append(node.spelling)

        for child in node.get_children():
            self.extract(child, templates)

    def analyze(self, translation_unit):
        templates = []
        self.extract(translation_unit.cursor, templates)
        return templates