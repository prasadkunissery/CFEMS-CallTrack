import sqlite3

def migrate():
    conn = sqlite3.connect('cfems_calltrack.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute("ALTER TABLE call_records ADD COLUMN attachment_path VARCHAR")
        conn.commit()
        print("Successfully added attachment_path column")
    except sqlite3.OperationalError as e:
        print(f"Migration might have already run or failed: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
