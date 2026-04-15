
import pyodbc
import os
from dotenv import load_dotenv

load_dotenv()

def check_data():
    server = os.getenv("DB_SERVER", "localhost")
    database = os.getenv("DB_NAME", "FarmaciasDB")
    username = os.getenv("DB_USER", "sa")
    password = os.getenv("DB_PASSWORD", "")
    driver = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")

    conn_str = f'DRIVER={{{driver}}};SERVER={server};DATABASE={database};UID={username};PWD={password}'
    
    try:
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombre, ip, estado_conexion FROM farmacias")
        rows = cursor.fetchall()
        print("Farmacias en DB:")
        for row in rows:
            print(f"ID: {row[0]}, Nombre: {row[1]}, IP: {row[2]}, Estado: {row[3]}")
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_data()
