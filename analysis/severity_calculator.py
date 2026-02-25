class SeverityCalculator:

    def __init__(self, conn):
        self.conn = conn

    def compute(self, repo_id):

        cursor = self.conn.cursor()

        # ---------
        # FAN-IN
        # ---------
        cursor.execute("""
            SELECT callee, COUNT(*) 
            FROM function_calls
            WHERE repo_id = ?
            GROUP BY callee
        """, (repo_id,))
        fan_in_map = dict(cursor.fetchall())

        # ---------
        # FAN-OUT
        # ---------
        cursor.execute("""
            SELECT caller, COUNT(*) 
            FROM function_calls
            WHERE repo_id = ?
            GROUP BY caller
        """, (repo_id,))
        fan_out_map = dict(cursor.fetchall())

        # ---------
        # GET FUNCTIONS
        # ---------
        cursor.execute("""
            SELECT id, name FROM functions
            WHERE repo_id = ?
        """, (repo_id,))
        functions = cursor.fetchall()

        # ---------
        # COMPUTE SCORE
        # ---------
        for func_id, name in functions:

            fan_in = fan_in_map.get(name, 0)
            fan_out = fan_out_map.get(name, 0)

            # Basic severity formula
            severity = (
                fan_in * 3 +
                fan_out * 2
            )

            cursor.execute("""
                UPDATE functions
                SET fan_in = ?, fan_out = ?, severity_score = ?
                WHERE id = ?
            """, (fan_in, fan_out, severity, func_id))

        self.conn.commit()