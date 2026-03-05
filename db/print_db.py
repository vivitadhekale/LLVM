import sqlite3


class DBPrinter:

    def __init__(self, db_path):
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row

    def get_existing_tables(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table'
            AND name NOT LIKE 'sqlite_%'
        """)
        return [row[0] for row in cursor.fetchall()]

    def print_table(self, table_name):
        cursor = self.conn.cursor()

        try:
            cursor.execute(f"SELECT * FROM {table_name}")
            rows = cursor.fetchall()
        except Exception as e:
            print(f"\nSkipping table {table_name}: {e}")
            return

        print(f"\n========== {table_name.upper()} ==========")

        if not rows:
            print("No data.")
            return

        for row in rows:
            print(dict(row))

    def print_all(self):
        tables = self.get_existing_tables()

        for table in tables:
            self.print_table(table)

    def print_severity(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT name, severity_score
            FROM functions
        """)

        print("\n========== SEVERITY SCORES ==========")
        for row in cursor.fetchall():
            print(row)