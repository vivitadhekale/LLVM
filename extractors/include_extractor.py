class IncludeExtractor:

    def analyze(self, translation_unit):
        includes = []

        for include in translation_unit.get_includes():

            source_file = include.source.name if include.source else None
            target_file = include.include.name if include.include else None
            line = include.location.line
            is_system = 1 if include.is_system else 0

            includes.append({
                "source_file": source_file,
                "target_file": target_file,
                "is_system": is_system,
                "line": line
            })

        return includes