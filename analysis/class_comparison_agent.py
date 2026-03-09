class ClassComparisonAgent:

    def __init__(self, db):
        self.db = db

    def run(self):
        old_classes = self.get_classes(repo_id=1)
        new_classes = self.get_classes(repo_id=2)

        old_map = {c["name"]: c for c in old_classes}
        new_map = {c["name"]: c for c in new_classes}

        all_classes = set(old_map.keys()) | set(new_map.keys())

        for cls in all_classes:
            self.compare_class(cls, old_map.get(cls), new_map.get(cls))