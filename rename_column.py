import pyodbc
import os
from dotenv import load_dotenv

load_dotenv()

DB_SERVER = os.getenv("DB_SERVER", "localhost")
DB_NAME = os.getenv("DB_NAME", "FarmaciasDB")
DB_USER = os.getenv("DB_USER", "sa")
DB_PASSWORD = os.getenv("DB_PASSWORD", "Farmacia123")
DB_DRIVER = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")

conn_str = f'DRIVER={{{DB_DRIVER}}};SERVER={DB_SERVER};DATABASE={DB_NAME};UID={DB_USER};PWD={DB_PASSWORD}'

try:
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()
    
    # Rename column
    print("Renaming column 'municipio' to 'provincia'...")
    cursor.execute("EXEC sp_rename 'farmacias.municipio', 'provincia', 'COLUMN';")
    conn.commit()
    print("Column renamed successfully!")
    
    conn.close()
except Exception as e:
    print(f"Error: {str(e)}")
