from azure import common
from langgraph import graph
from matplotlib.pylab import diff


class ASTDiffEngine:

    def __init__(self, db):
        self.db = db
        self.conn = db.conn

    # ---------------------------------------------------------
    # STEP 1: BUILD FUNCTION MAP
    # ---------------------------------------------------------

    def build_function_map(self, repo_id):
        """
        Returns:
            {
                fully_qualified_name: {
                    return_type,
                    parameters,
                    access,
                    is_static,
                    is_const
                }
            }
        """

        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT name, return_type, parameters,
                   access, is_static, is_const
            FROM functions
            WHERE repo_id=?
        """, (repo_id,))

        rows = cursor.fetchall()

        function_map = {}

        for row in rows:
            name, return_type, parameters, access, is_static, is_const = row

            function_map[name] = {
            "return_type": return_type or "",
            "parameters": parameters or "",
            "access": access or "",
            "is_static": int(is_static) if is_static is not None else 0,
            "is_const": int(is_const) if is_const is not None else 0
            }

        return function_map
    
    def build_call_graph(self, repo_id):
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT caller, callee
            FROM function_calls
            WHERE repo_id=?
            """, (repo_id,))

        rows = cursor.fetchall()

        graph = {}

        for caller, callee in rows:
            graph.setdefault(caller, set()).add(callee)

        return graph
    
    def build_inheritance_map(self, repo_id):
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT child, parent
            FROM inheritance
            WHERE repo_id=?
            """, (repo_id,))

        rows = cursor.fetchall()

        inh = {}

        for child, parent in rows:
            inh.setdefault(child, set()).add(parent)

        return inh

    # ---------------------------------------------------------
    # STEP 2: COMPARE SIGNATURES
    # ---------------------------------------------------------

    def compare_repositories(self, old_repo_id, new_repo_id):

        old_funcs = self.build_function_map(old_repo_id)
        new_funcs = self.build_function_map(new_repo_id)

        old_calls = self.build_call_graph(old_repo_id)
        new_calls = self.build_call_graph(new_repo_id)

        old_inh = self.build_inheritance_map(old_repo_id)
        new_inh = self.build_inheritance_map(new_repo_id)

        diff = {
        "added_functions": [],
        "removed_functions": [],
        "modified_functions": [],
        "inheritance_changes": [],
        "call_changes": []
        }

    # ---------------------------------------------------------
    # 1️⃣ FUNCTION ADD / REMOVE
    # ---------------------------------------------------------
        old_set = set(old_funcs.keys())
        new_set = set(new_funcs.keys())

        diff["added_functions"] = sorted(new_set - old_set)
        diff["removed_functions"] = sorted(old_set - new_set)

    # ---------------------------------------------------------
    # 2️⃣ SIGNATURE / RETURN / ACCESS / PARAM CHANGES
    # --------------------------------------------------------  
        common = old_set.intersection(new_set)

        for name in common:

            old_sig = old_funcs[name]
            new_sig = new_funcs[name]

            changes = {}

            for field in ["return_type", "parameters",
                      "access", "is_static", "is_const"]:

                if old_sig[field] != new_sig[field]:
                    changes[field] = {
                    "old": old_sig[field],
                    "new": new_sig[field]
                }

            if changes:
                diff["modified_functions"].append({
                "name": name,
                "changes": changes
            })

    # ---------------------------------------------------------
    # 3️⃣ INHERITANCE MODIFICATIONS
    # ---------------------------------------------------------
        all_classes = set(old_inh.keys()) | set(new_inh.keys())

        for cls in all_classes:

            old_parents = old_inh.get(cls, set())
            new_parents = new_inh.get(cls, set())

            if old_parents != new_parents:
                diff["inheritance_changes"].append({
                "class": cls,
                "old_parents": list(old_parents),
                "new_parents": list(new_parents)
            })

    # ---------------------------------------------------------
    # 4️⃣ CALL GRAPH CHANGES
    # ---------------------------------------------------------
        all_callers = set(old_calls.keys()) | set(new_calls.keys())

        for caller in all_callers:

            old_callees = old_calls.get(caller, set())
            new_callees = new_calls.get(caller, set())

            added_calls = new_callees - old_callees
            removed_calls = old_callees - new_callees

            if added_calls or removed_calls:
                diff["call_changes"].append({
                "caller": caller,
                "added_calls": list(added_calls),
                "removed_calls": list(removed_calls)
            })

        return diff