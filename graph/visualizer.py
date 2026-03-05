import networkx as nx
import matplotlib.pyplot as plt


# =========================================================
# 1️⃣ ORIGINAL SIMPLE FUNCTION CALL GRAPH (Basic Version)
# =========================================================
def visualize_call_graph_basic(db):

    cursor = db.conn.cursor()

    cursor.execute("""
        SELECT caller, callee
        FROM function_calls
    """)

    edges = cursor.fetchall()

    if not edges:
        return None

    G = nx.DiGraph()

    for caller, callee in edges:
        G.add_edge(caller, callee)

    fig, ax = plt.subplots(figsize=(8, 6))
    pos = nx.spring_layout(G)

    nx.draw(
        G,
        pos,
        ax=ax,
        with_labels=True,
        node_size=2500,
        node_color="lightblue",
        font_size=10,
        arrows=True
    )

    ax.set_title("Function Call Graph (Basic)")

    return fig


# =========================================================
# 2️⃣ UPDATED FUNCTION CALL GRAPH (Severity Colored)
# =========================================================
def visualize_call_graph(db, repo_id=None):

    cursor = db.conn.cursor()

    if repo_id:
        cursor.execute("""
            SELECT caller, callee
            FROM function_calls
            WHERE repo_id=?
        """, (repo_id,))
    else:
        cursor.execute("""
            SELECT caller, callee
            FROM function_calls
        """)

    edges = cursor.fetchall()

    if not edges:
        return None

    G = nx.DiGraph()

    # Add edges
    for caller, callee in edges:
        G.add_edge(caller, callee)

    # Fetch severity scores
    if repo_id:
        cursor.execute("""
            SELECT name, severity_score
            FROM functions
            WHERE repo_id=?
        """, (repo_id,))
    else:
        cursor.execute("""
            SELECT name, severity_score
            FROM functions
        """)

    severity_map = dict(cursor.fetchall())

    node_colors = []
    for node in G.nodes():
        severity = severity_map.get(node, 0)

        if severity >= 6:
            node_colors.append("red")
        elif severity >= 3:
            node_colors.append("orange")
        else:
            node_colors.append("lightgreen")

    fig, ax = plt.subplots(figsize=(10, 8))
    pos = nx.spring_layout(G, seed=42)

    nx.draw(
        G,
        pos,
        ax=ax,
        with_labels=True,
        node_size=2500,
        node_color=node_colors,
        font_size=9,
        arrows=True
    )

    ax.set_title("Function Call Graph (Severity Colored)")

    return fig


# =========================================================
# 3️⃣ UNIFIED SEMANTIC GRAPH (Multi-Layer Graph)
# =========================================================
def visualize_semantic_graph(G):

    if G is None or len(G.nodes) == 0:
        return None

    pos = nx.spring_layout(G, seed=42)

    node_colors = []
    edge_colors = []

    # -----------------------------
    # Node Coloring by Type
    # -----------------------------
    for node, data in G.nodes(data=True):

        node_type = data.get("type")

        if node_type == "function":
            severity = data.get("severity", 0)

            if severity >= 6:
                node_colors.append("red")
            elif severity >= 3:
                node_colors.append("orange")
            else:
                node_colors.append("lightgreen")

        elif node_type == "class":
            node_colors.append("skyblue")

        elif node_type == "file":
            node_colors.append("gray")

        else:
            node_colors.append("white")

    # -----------------------------
    # Edge Coloring by Relationship
    # -----------------------------
    for u, v, data in G.edges(data=True):

        edge_type = data.get("type")

        if edge_type == "calls":
            edge_colors.append("black")

        elif edge_type == "inherits":
            edge_colors.append("blue")

        elif edge_type == "includes":
            edge_colors.append("purple")

        else:
            edge_colors.append("gray")

    # -----------------------------
    # Draw Graph
    # -----------------------------
    fig, ax = plt.subplots(figsize=(14, 10))

    nx.draw(
        G,
        pos,
        ax=ax,
        with_labels=True,
        node_color=node_colors,
        edge_color=edge_colors,
        node_size=2000,
        font_size=8,
        arrows=True
    )

    ax.set_title("Unified Semantic Graph")

    return fig

def visualize_repo_comparison(G_old, G_new):

    import matplotlib.pyplot as plt
    import networkx as nx

    # -----------------------------
    # Node Comparison
    # -----------------------------
    old_nodes = set(G_old.nodes())
    new_nodes = set(G_new.nodes())

    added_nodes = new_nodes - old_nodes
    removed_nodes = old_nodes - new_nodes
    common_nodes = old_nodes & new_nodes

    # -----------------------------
    # Build Combined Graph
    # -----------------------------
    G_combined = nx.MultiDiGraph()

    # Add all nodes from both graphs
    for node in new_nodes:
        G_combined.add_node(node)

    for node in removed_nodes:
        G_combined.add_node(node)

    # Add edges from NEW graph (current structure)
    for u, v, data in G_new.edges(data=True):
        G_combined.add_edge(u, v, **data)

    # -----------------------------
    # Node Coloring
    # -----------------------------
    node_colors = []

    for node in G_combined.nodes():

        if node in added_nodes:
            node_colors.append("green")     # Added in NEW

        elif node in removed_nodes:
            node_colors.append("red")       # Removed from OLD

        else:
            node_colors.append("lightgray") # Common

    # -----------------------------
    # Edge Coloring
    # -----------------------------
    edge_colors = []

    for u, v, data in G_combined.edges(data=True):

        edge_type = data.get("type")

        if edge_type == "calls":
            edge_colors.append("black")

        elif edge_type == "inherits":
            edge_colors.append("blue")

        elif edge_type == "includes":
            edge_colors.append("purple")

        else:
            edge_colors.append("gray")

    # -----------------------------
    # Draw Graph
    # -----------------------------
    pos = nx.spring_layout(G_combined, seed=42)

    fig, ax = plt.subplots(figsize=(14, 10))

    nx.draw(
        G_combined,
        pos,
        ax=ax,
        with_labels=True,
        node_color=node_colors,
        edge_color=edge_colors,
        node_size=2200,
        font_size=8,
        arrows=True
    )

    ax.set_title("Repository Semantic Comparison\n(Green=Added, Red=Removed, Gray=Common)")

    return fig