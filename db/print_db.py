import sqlite3


class DBPrinter:

    def __init__(self, db_path="ast_data.db"):
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row

    def print_table(self, table_name):
        cursor = self.conn.cursor()
        cursor.execute(f"SELECT * FROM {table_name}")
        rows = cursor.fetchall()

        print(f"\n========== {table_name.upper()} ==========")

        if not rows:
            print("No Data Found")
            return

        for row in rows:
            print(dict(row))

    def print_all(self):
        tables = [
            "repositories",
            "functions",
            "classes",
            "variables",
            "includes",
            "namespaces",
            "templates",
            "inheritance",
            "function_calls"
        ]
    

        for table in tables:
            self.print_table(table)

    def print_severity(self):
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT name, fan_in, fan_out, severity_score
            FROM functions
            ORDER BY severity_score DESC
        """)

        rows = cursor.fetchall()

        print("\n--- Function Severity Ranking ---")
        for name, fan_in, fan_out, score in rows:
            print(f"{name} | fan_in={fan_in} | fan_out={fan_out} | severity={score}")