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

            cursor.executemany("""
            INSERT INTO functions(
            repo_id,
            file_id,
            name,
            return_type,
            parameters,
            template_parameters,
            concepts,
            is_template,
            access,
            is_static,
            is_const,
            line
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
            (
                repo_id,
                d["file_id"],
                d["name"],
                d.get("return_type"),
                d.get("parameters"),
                d.get("template_parameters"),
                d.get("concepts"),
                d.get("is_template", 0),
                d.get("access"),
                d.get("is_static"),
                d.get("is_const"),
                d["line"]
            )
            for d in data_list
        ]
    )
        elif table == "classes":
            cursor.executemany(
        """
        INSERT INTO classes
        (
            repo_id,
            file_id,
            name,
            kind,
            line
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        [
            (
                repo_id,
                d["file_id"],
                d["name"],
                d.get("kind"),
                d["line"]
            )
            for d in data_list
        ]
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

        elif table == "file_includes":
            cursor.executemany(
            """
                INSERT OR IGNORE INTO file_includes
                (repo_id, source_file_id, target_file_id, include_type)
                VALUES (?, ?, ?, ?)
                """,
            [
                (repo_id, d["source_file_id"], d["target_file_id"], d["include_type"])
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
        
        elif table == "files":
            cursor.executemany(
        """
        INSERT OR IGNORE INTO files (repo_id, path)
        VALUES (?, ?)
        """,
        [(repo_id, d["path"]) for d in data_list]
    )


        self.conn.commit()

    def close(self):
        self.conn.close()