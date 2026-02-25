import sqlite3
from db.schema import create_tables


class DBManager:

    def __init__(self, db_path="ast_data.db"):
        self.conn = sqlite3.connect(db_path)
        create_tables(self.conn)

    def insert_repository(self, name):
        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO repositories (name) VALUES (?)", (name,))
        self.conn.commit()
        return cursor.lastrowid

    def insert_many(self, table, repo_id, data_list):

        cursor = self.conn.cursor()

        if table == "functions":
            cursor.executemany(
                "INSERT INTO functions (repo_id, name, return_type, line) VALUES (?, ?, ?, ?)",
                [(repo_id, d["name"], d["return_type"], d["line"]) for d in data_list]
            )

        elif table == "classes":
            cursor.executemany(
                "INSERT INTO classes (repo_id, name, line) VALUES (?, ?, ?)",
                [(repo_id, d["name"], d["line"]) for d in data_list]
            )

        elif table == "variables":
            cursor.executemany(
                """
        INSERT INTO variables 
        (repo_id, name, type, line, scope, is_static, is_const, access)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                repo_id,
                d["name"],
                d["type"],
                d["line"],
                d["scope"],
                d["is_static"],
                d["is_const"],
                d["access"]
            )
            for d in data_list
        ]
            )

        elif table == "includes":
            cursor.executemany(
                """
        INSERT INTO includes
        (repo_id, source_file, target_file, is_system, line)
        VALUES (?, ?, ?, ?, ?)
        """,
        [
            (
                repo_id,
                d["source_file"],
                d["target_file"],
                d["is_system"],
                d["line"]
            )
            for d in data_list
        ]
            )

        elif table == "namespaces":
            cursor.executemany(
                "INSERT INTO namespaces (repo_id, name) VALUES (?, ?)",
                [(repo_id, name) for name in data_list]
            )

        elif table == "templates":
            cursor.executemany(
                "INSERT INTO templates (repo_id, name) VALUES (?, ?)",
                [(repo_id, name) for name in data_list]
            )

        elif table == "inheritance":
            cursor.executemany(
                "INSERT INTO inheritance (repo_id, child, parent) VALUES (?, ?, ?)",
                [(repo_id, d["child"], d["parent"]) for d in data_list]
            )

        elif table == "function_calls":
            cursor.executemany(
                "INSERT INTO function_calls (repo_id, caller, callee) VALUES (?, ?, ?)",
                [(repo_id, d["caller"], d["callee"]) for d in data_list]
            )

        self.conn.commit()