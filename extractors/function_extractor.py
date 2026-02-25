from clang import cindex


class FunctionExtractor:

    def extract(self, node, functions):
        if node.kind in [
            cindex.CursorKind.FUNCTION_DECL,
            cindex.CursorKind.CXX_METHOD
        ]:
            functions.append({
                "name": node.spelling,
                "return_type": node.result_type.spelling,
                "line": node.location.line
            })

        for child in node.get_children():
            self.extract(child, functions)

    def analyze(self, translation_unit):
        functions = []
        self.extract(translation_unit.cursor, functions)
        return functions