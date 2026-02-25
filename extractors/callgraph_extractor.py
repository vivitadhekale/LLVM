from clang import cindex


class CallGraphExtractor:

    def extract(self, node, calls, current_function=None):

        if node.kind in [
            cindex.CursorKind.FUNCTION_DECL,
            cindex.CursorKind.CXX_METHOD
        ]:
            current_function = node.spelling

        if node.kind == cindex.CursorKind.CALL_EXPR:
            calls.append({
                "caller": current_function,
                "callee": node.spelling
            })

        for child in node.get_children():
            self.extract(child, calls, current_function)

    def analyze(self, translation_unit):
        calls = []
        self.extract(translation_unit.cursor, calls)
        return calls