import os
import sqlite3

def check_db():
    print("Checking database...")
    if not os.path.exists('resumes.db'):
        print("Database 'resumes.db' does not exist!")
        return
    
    conn = sqlite3.connect('resumes.db')
    c = conn.cursor()
    c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='scans'")
    table_exists = c.fetchone()
    if not table_exists:
        print("Table 'scans' does not exist!")
    else:
        print("Table 'scans' exists.")
        
    c.execute("SELECT * FROM scans")
    rows = c.fetchall()
    print(f"Found {len(rows)} records in 'scans' table.")
    for row in rows:
        print(row)
        
    conn.close()

if __name__ == "__main__":
    check_db()
