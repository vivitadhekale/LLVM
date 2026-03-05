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
    file_id INTEGER,

    -- Identity
    name TEXT,                      -- Fully qualified + overload signature
    return_type TEXT,
    parameters TEXT,

    -- Template & C++20
    template_parameters TEXT,
    concepts TEXT,
    is_template INTEGER DEFAULT 0,

    -- C++ modifiers
    access TEXT,
    is_static INTEGER,
    is_const INTEGER,

    -- Location
    line INTEGER,

    -- Impact metrics
    severity_score REAL DEFAULT 0,
    fan_in INTEGER DEFAULT 0,
    fan_out INTEGER DEFAULT 0
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS classes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    repo_id INTEGER,
    file_id INTEGER,

    name TEXT,
    kind TEXT,          -- class / struct / enum / class_template / specialization
    line INTEGER
    );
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
    CREATE TABLE IF NOT EXISTS file_includes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    repo_id INTEGER,
    source_file_id INTEGER,
    target_file_id INTEGER,
    include_type TEXT,
    UNIQUE(repo_id, source_file_id, target_file_id)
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

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    repo_id INTEGER,
    path TEXT,
    severity_score REAL DEFAULT 0,
    UNIQUE(repo_id, path)
    );

    """)
    
    conn.commit()