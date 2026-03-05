import networkx as nx


def build_semantic_graph(db, repo_id=None):

    G = nx.MultiDiGraph()  # supports multiple edge types
    cursor = db.conn.cursor()

    # ----------------------------
    # 1️⃣ Add Function Nodes
    # ----------------------------
    if repo_id:
        cursor.execute("SELECT name, severity_score FROM functions WHERE repo_id=?", (repo_id,))
    else:
        cursor.execute("SELECT name, severity_score FROM functions")

    for name, severity in cursor.fetchall():
        G.add_node(name, type="function", severity=severity)

    # ----------------------------
    # 2️⃣ Add Class Nodes
    # ----------------------------
    if repo_id:
        cursor.execute("SELECT name FROM classes WHERE repo_id=?", (repo_id,))
    else:
        cursor.execute("SELECT name FROM classes")

    for (name,) in cursor.fetchall():
        G.add_node(name, type="class")

    # ----------------------------
    # 3️⃣ Add Call Edges
    # ----------------------------
    if repo_id:
        cursor.execute("SELECT caller, callee FROM function_calls WHERE repo_id=?", (repo_id,))
    else:
        cursor.execute("SELECT caller, callee FROM function_calls")

    for caller, callee in cursor.fetchall():
        G.add_edge(caller, callee, type="calls")

    # ----------------------------
    # 4️⃣ Add Inheritance Edges
    # ----------------------------
    if repo_id:
        cursor.execute("SELECT child, parent FROM inheritance WHERE repo_id=?", (repo_id,))
    else:
        cursor.execute("SELECT child, parent FROM inheritance")

    for child, parent in cursor.fetchall():
        G.add_edge(child, parent, type="inherits")

    if repo_id:
        cursor.execute("SELECT id, path FROM files WHERE repo_id=?", (repo_id,))
    else:
        cursor.execute("SELECT id, path FROM files")

    file_map = {}

    for file_id, path in cursor.fetchall():
        G.add_node(path, type="file")
        file_map[file_id] = path

    # ----------------------------
    # 6️⃣ Add Include Edges
    # ----------------------------
    if repo_id:
        cursor.execute("""
            SELECT source_file_id, target_file_id
            FROM file_includes
            WHERE repo_id=?
            """, (repo_id,))
    else:
        cursor.execute("""
        SELECT source_file_id, target_file_id
        FROM file_includes
    """)
    for src_id, tgt_id in cursor.fetchall():
        if src_id in file_map and tgt_id in file_map:
            G.add_edge(file_map[src_id], file_map[tgt_id], type="includes")

    return G

