#!/usr/bin/env python3
"""Setup database: create schema and seed data."""

import sqlite3
from pathlib import Path
import sys

DB_PATH = Path("prisma/dev.db")
MIGRATION_FILE = Path("prisma/migrations/20260605072356_init/migration.sql")

def setup_database():
    """Create schema and seed database."""
    
    # Delete existing database if it exists (start fresh)
    if DB_PATH.exists():
        DB_PATH.unlink()
        print("✓ Deleted existing database")
    
    # Connect to database (creates it if doesn't exist)
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    
    # Read and execute migration SQL
    print("✓ Running migrations...")
    if not MIGRATION_FILE.exists():
        print(f"✗ Migration file not found: {MIGRATION_FILE}")
        sys.exit(1)
    
    with open(MIGRATION_FILE, 'r') as f:
        migration_sql = f.read()
    
    # Remove SQL comments for better compatibility
    lines = []
    for line in migration_sql.split('\n'):
        # Skip comment lines starting with --
        if not line.strip().startswith('--'):
            lines.append(line)
    cleaned_sql = '\n'.join(lines)
    
    # Use executescript to handle complex SQL with constraints
    cursor.executescript(cleaned_sql)
    
    conn.commit()
    
    # Verify tables were created
    cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'")
    table_count = cursor.fetchone()[0]
    print(f"✓ Schema created ({table_count} tables)")
    conn.close()
    
    # Now seed the data
    print("\n✓ Seeding test data...")
    import seed
    seed.seed_database()

if __name__ == "__main__":
    setup_database()
