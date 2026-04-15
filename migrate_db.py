from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

DB_SERVER = os.getenv("DB_SERVER", "localhost")
DB_NAME = os.getenv("DB_NAME", "FarmaciasDB")
DB_USER = os.getenv("DB_USER", "sa")
DB_PASSWORD = os.getenv("DB_PASSWORD", "Farmacia123")
DB_DRIVER = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")

connection_string = (
    f"mssql+pyodbc://{DB_USER}:{DB_PASSWORD}@{DB_SERVER}/{DB_NAME}"
    f"?driver={DB_DRIVER.replace(' ', '+')}"
)

engine = create_engine(connection_string)

def migrate():
    columns_to_add = [
        ("categoria", "NVARCHAR(100)"),
        ("region", "NVARCHAR(100)"),
        ("provincia", "NVARCHAR(100)"),
        ("contacto", "NVARCHAR(50)"),
        ("codigo", "NVARCHAR(50)"),
        ("ip", "NVARCHAR(50)"),
        ("isp", "NVARCHAR(50)"),
        ("estado_conexion", "INT DEFAULT 0"),
        ("fecha_ultimo_chequeo", "NVARCHAR(50)")
    ]
    
    with engine.connect() as conn:
        for col_name, col_type in columns_to_add:
            print(f"Checking column: {col_name}")
            # Check if column exists
            check_sql = text(f"SELECT * FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = 'farmacias' AND COLUMN_NAME = '{col_name}'")
            result = conn.execute(check_sql).fetchone()
            
            if not result:
                print(f"Adding column {col_name}...")
                add_sql = text(f"ALTER TABLE farmacias ADD {col_name} {col_type}")
                conn.execute(add_sql)
                print(f"Column {col_name} added successfully.")
            else:
                print(f"Column {col_name} already exists.")
        
        conn.commit()
    print("Migration complete.")

if __name__ == "__main__":
    migrate()
