import os
from turtle import st
from venv import logger
from extractors.base_parser import BaseParser
from extractors.function_extractor import FunctionExtractor
from extractors.class_extractor import ClassExtractor
from extractors.variable_extractor import VariableExtractor
from extractors.include_extractor import IncludeExtractor
from extractors.callgraph_extractor import CallGraphExtractor
from extractors.inheritance_extractor import InheritanceExtractor
from extractors.template_extractor import TemplateExtractor
from extractors.namespace_extractor import NamespaceExtractor
from db.db_manager import DBManager
from analysis.severity_calculator import SeverityCalculator
from db.print_db import DBPrinter
from graph.semantic_graph import build_semantic_graph
from graph.visualizer import visualize_call_graph, visualize_repo_comparison, visualize_semantic_graph
import networkx as nx
import matplotlib.pyplot as plt
from db.db_manager import DBManager
from analysis.ast_diff_engine import ASTDiffEngine

LIBCLANG_PATH = "C:/Program Files/LLVM/bin/libclang.dll"


# ---------------------------------------------------------
# Process Single Repository (Same as your main.py logic)
# ---------------------------------------------------------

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

    # Fetch severity for coloring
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

    # Create plot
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

def process_repo(repo_path, repo_name, logger):

    logger(f"\n📦 Processing {repo_name}")

    parser = BaseParser(LIBCLANG_PATH)
    db = DBManager("ast_data.db")

    repo_id = db.insert_repository(repo_name)

    for root, _, files in os.walk(repo_path):
        for file in files:
            if file.endswith(".cpp") or file.endswith(".h"):

                file_path = os.path.join(root, file)
                logger(f"📄 Parsing file: {file}")

                tu = parser.parse(file_path)

                # Run your existing extractors
                functions = FunctionExtractor(repo_id, db).analyze(tu)
                classes = ClassExtractor(repo_id, db).analyze(tu)
                variables = VariableExtractor().analyze(tu)
                includes = IncludeExtractor(repo_id, db).analyze(tu)
                calls = CallGraphExtractor().analyze(tu)
                inheritance = InheritanceExtractor().analyze(tu)
                templates = TemplateExtractor().analyze(tu)
                namespaces = NamespaceExtractor().analyze(tu)

                # Insert into DB
                db.insert_many("functions", repo_id, functions)
                db.insert_many("classes", repo_id, classes)
                db.insert_many("variables", repo_id, variables)
                # db.insert_many("includes", repo_id, includes)
                db.insert_many("function_calls", repo_id, calls)
                db.insert_many("inheritance", repo_id, inheritance)
                db.insert_many("templates", repo_id, templates)
                db.insert_many("namespaces", repo_id, namespaces)

                logger(f"✅ Extracted data from {file}")

    logger("📊 Computing Severity Scores...")
    SeverityCalculator(db.conn).compute(repo_id)

    logger(f"✅ {repo_name} Processing Complete")

    db.close()

    return repo_id


# ---------------------------------------------------------
# Full Pipeline (Currently Analysis Only)
# ---------------------------------------------------------


def run_full_pipeline(old_repo_path, new_repo_path, logger):
    import os

    if os.path.exists("ast_data.db"):
        os.remove("ast_data.db")

    logger("🚀 Starting Semantic Analysis Pipeline")

    old_repo_id = process_repo(old_repo_path, "OLD_REPO", logger)
    new_repo_id = process_repo(new_repo_path, "NEW_REPO", logger)

    logger("📊 Both repositories analyzed successfully.")
    # logger("🖨️ Printing Extracted Data to Terminal...")

    # -----------------------------------------
    # PRINT DATABASE CONTENTS TO TERMINAL
    # -----------------------------------------

    printer = DBPrinter("ast_data.db")
    printer.print_all()

    db = DBManager("ast_data.db")
    diff_engine = ASTDiffEngine(db)
    diff_result = diff_engine.compare_repositories(old_repo_id, new_repo_id)

    print("\n========== AST DIFF ==========")

    # ---------------------------------------------------
    # ADDED FUNCTIONS
    # ---------------------------------------------------
    print("\n🟢 ADDED FUNCTIONS:")
    for f in diff_result["added_functions"]:
        print("  +", f)

    # ---------------------------------------------------
    # REMOVED FUNCTIONS
    # ---------------------------------------------------
    print("\n🔴 REMOVED FUNCTIONS:")
    for f in diff_result["removed_functions"]:
        print("  -", f)

    # ---------------------------------------------------
    # MODIFIED FUNCTIONS
    # ---------------------------------------------------
    print("\n🟡 MODIFIED FUNCTIONS:")
    for m in diff_result["modified_functions"]:
        print("  *", m["name"])
        for field, values in m["changes"].items():
            print(f"      {field}: {values['old']} -> {values['new']}")

    # ---------------------------------------------------
    # INHERITANCE CHANGES
    # ---------------------------------------------------
    print("\n🔵 INHERITANCE CHANGES:")
    for item in diff_result["inheritance_changes"]:
        print("  *", item["class"])
        print("      old parents:", item["old_parents"])
        print("      new parents:", item["new_parents"])

    # ---------------------------------------------------
    # CALL GRAPH CHANGES
    # ---------------------------------------------------
    print("\n🟣 CALL GRAPH CHANGES:")
    for item in diff_result["call_changes"]:
        print("  *", item["caller"])
        print("      added calls:", item["added_calls"])
        print("      removed calls:", item["removed_calls"])
    
    # db = DBManager("ast_data.db")
    # logger("📈 Building OLD semantic graph...")
    G_old = build_semantic_graph(db, old_repo_id)

    # logger("📈 Building NEW semantic graph...")
    G_new = build_semantic_graph(db, new_repo_id)

    logger("🔍 Comparing repositories...")
    fig = visualize_repo_comparison(G_old, G_new)

    db.close()

    return {
    "diff": diff_result,
    "figure": fig
}
    # db = DBManager("ast_data.db")

    # fig = visualize_call_graph(db, new_repo_id)

    # if fig:
    #     import streamlit as st
    #     st.pyplot(fig)
    # else:
    #     logger("No function calls found to visualize.")

    # G_old = build_semantic_graph(db, old_repo_id)
    # G_new = build_semantic_graph(db, new_repo_id)

    # fig_old = visualize_semantic_graph(G_old)
    # fig_new = visualize_semantic_graph(G_new)

    # if fig_old and fig_new:
    #     st.pyplot(fig_old)
    #     st.pyplot(fig_new)
    # db.close()

    # print("\n================ DATABASE CONTENT ================")
    # printer.print_all()

    # print("\n================ SEVERITY SCORES ================")
    # printer.print_severity()

    # logger("✅ Data printed in terminal successfully.")
