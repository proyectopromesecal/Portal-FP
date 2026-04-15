
import pyodbc
import os
from dotenv import load_dotenv

load_dotenv()

def update_db():
    server = os.getenv("DB_SERVER", "localhost")
    database = os.getenv("DB_NAME", "FarmaciasDB")
    username = os.getenv("DB_USER", "sa")
    password = os.getenv("DB_PASSWORD", "")
    driver = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")

    conn_str = f'DRIVER={{{driver}}};SERVER={server};DATABASE={database};UID={username};PWD={password}'
    
    try:
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()
        
        print(f"Conectado a la base de datos {database}...")
        
        # Verificar si las columnas ya existen
        cursor.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = 'farmacias' AND COLUMN_NAME = 'estado_conexion'")
        if not cursor.fetchone():
            print("Agregando columna estado_conexion...")
            cursor.execute("ALTER TABLE farmacias ADD estado_conexion INT DEFAULT 0")
        else:
            print("La columna estado_conexion ya existe.")
            
        cursor.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = 'farmacias' AND COLUMN_NAME = 'fecha_ultimo_chequeo'")
        if not cursor.fetchone():
            print("Agregando columna fecha_ultimo_chequeo...")
            cursor.execute("ALTER TABLE farmacias ADD fecha_ultimo_chequeo NVARCHAR(50)")
        else:
            print("La columna fecha_ultimo_chequeo ya existe.")
            
        cursor.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = 'farmacias' AND COLUMN_NAME = 'estado'")
        if not cursor.fetchone():
            print("Agregando columna estado...")
            cursor.execute("ALTER TABLE farmacias ADD estado NVARCHAR(50) DEFAULT 'Abierta'")
        else:
            print("La columna estado ya existe.")
            
        conn.commit()
        print("Base de datos actualizada exitosamente.")
        conn.close()
        
    except Exception as e:
        print(f"Error al actualizar la base de datos: {e}")

if __name__ == "__main__":
    update_db()
