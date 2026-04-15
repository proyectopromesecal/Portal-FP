import pyodbc
import os
from dotenv import load_dotenv

load_dotenv()

def migrate():
    # Load environment variables
    db_server = os.getenv("DB_SERVER", "localhost")
    db_name = os.getenv("DB_NAME", "POSFP")
    db_user = os.getenv("DB_USER", "sa")
    db_password = os.getenv("DB_PASSWORD", "Farmacia123")
    db_driver = os.getenv("DB_DRIVER", "{ODBC Driver 17 for SQL Server}")

    conn_str = f'DRIVER={db_driver};SERVER={db_server};DATABASE={db_name};UID={db_user};PWD={db_password}'
    
    try:
        conn = pyodbc.connect(conn_str, autocommit=True)
        cursor = conn.cursor()
        
        print("Adding 'ip' column...")
        try:
            cursor.execute("ALTER TABLE farmacias ADD ip NVARCHAR(50)")
        except Exception as e:
            print(f"IP column might already exist: {e}")

        print("Adding 'isp' column...")
        try:
            cursor.execute("ALTER TABLE farmacias ADD isp NVARCHAR(50)")
        except Exception as e:
            print(f"ISP column might already exist: {e}")

        print("Migration completed successfully!")
        conn.close()
    except Exception as e:
        print(f"Error during migration: {e}")

if __name__ == "__main__":
    migrate()
