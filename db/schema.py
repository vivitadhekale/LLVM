def create_tables(conn):
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS repositories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS functions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    repo_id INTEGER,
    name TEXT,
    return_type TEXT,
    line INTEGER,
    severity_score REAL DEFAULT 0,
    fan_in INTEGER DEFAULT 0,
    fan_out INTEGER DEFAULT 0
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS classes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        repo_id INTEGER,
        name TEXT,
        line INTEGER
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS variables (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    repo_id INTEGER,
    name TEXT,
    type TEXT,
    line INTEGER,
    scope TEXT,
    is_static INTEGER,
    is_const INTEGER,
    access TEXT
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS includes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    repo_id INTEGER,
    source_file TEXT,
    target_file TEXT,
    is_system INTEGER,
    line INTEGER
);
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS namespaces (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        repo_id INTEGER,
        name TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS templates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        repo_id INTEGER,
        name TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS inheritance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        repo_id INTEGER,
        child TEXT,
        parent TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS function_calls (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        repo_id INTEGER,
        caller TEXT,
        callee TEXT
    )
    """)

    conn.commit()