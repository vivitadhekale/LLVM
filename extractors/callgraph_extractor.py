from clang import cindex


class CallGraphExtractor:

    def _get_qualified_name(self, node):
        names = []

        while node and node.kind != cindex.CursorKind.TRANSLATION_UNIT:
            if node.spelling:
                names.append(node.spelling)
            node = node.semantic_parent

        names.reverse()
        return "::".join(names)

    def extract(self, node, calls, current_function=None):

        # Track current function context
        if node.kind in [
            cindex.CursorKind.FUNCTION_DECL,
            cindex.CursorKind.CXX_METHOD
        ]:
            current_function = self._get_qualified_name(node)

        # Only process CALL_EXPR
        if node.kind == cindex.CursorKind.CALL_EXPR:

            callee_name = None

            # Safe referenced resolution
            if node.referenced:
                callee_name = self._get_qualified_name(node.referenced)

                # Version-safe template detection
                if node.referenced.kind.name == "FUNCTION_TEMPLATE":

                    template_args = []

                    for arg in node.get_children():
                        try:
                            template_args.append(arg.type.spelling)
                        except Exception:
                            pass

                    if template_args:
                        callee_name += f"<{','.join(template_args)}>"

            else:
                # Unresolved call fallback
                callee_name = node.spelling or "UNKNOWN_CALL"

            # Only append if inside a function
            if current_function and callee_name:
                calls.append({
                    "caller": current_function,
                    "callee": callee_name
                })

        # Continue traversal
        for child in node.get_children():
            self.extract(child, calls, current_function)

    def analyze(self, translation_unit):
        calls = []
        self.extract(translation_unit.cursor, calls)
        return calls