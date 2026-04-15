import pandas as pd
import os
from sqlalchemy.orm import Session
from backend.database import SessionLocal
from backend.models import Farmacia

def get_isp(ip):
    if not ip or not isinstance(ip, str):
        return None
    if ip.startswith("10.10."):
        return "Claro"
    if ip.startswith("172.125."):
        return "Altice"
    return None

def update_ips():
    file_path = r"c:\Temp\Mapa-Farmacias\database\IP PortalFP.xlsx"
    if not os.path.exists(file_path):
        print(f"Error: No se encontró el archivo en {file_path}")
        return

    print(f"Leyendo archivo: {file_path}")
    try:
        # Leer el archivo Excel
        df = pd.read_excel(file_path)
        
        # Mostrar columnas para depuración
        print("Columnas encontradas:", df.columns.tolist())
        
        # Verificar si las columnas requeridas existen (basado en el prompt del usuario)
        # El usuario mencionó 'CODIGO FP', asumimos que existe o algo similar
        col_codigo = "CODIGO FP"
        col_ip = "IP"
        
        if col_codigo not in df.columns or col_ip not in df.columns:
            print(f"Error: No se encontraron las columnas '{col_codigo}' o '{col_ip}'")
            return

        db = SessionLocal()
        updates_count = 0
        not_found_count = 0

        for index, row in df.iterrows():
            codigo = str(row[col_codigo]).strip()
            ip = str(row[col_ip]).strip()
            
            if codigo and ip and ip != "nan" and codigo != "nan":
                # Buscar farmacia por código
                farmacia = db.query(Farmacia).filter(Farmacia.codigo == codigo).first()
                
                if farmacia:
                    isp = get_isp(ip)
                    farmacia.ip = ip
                    if isp:
                        farmacia.isp = isp
                    updates_count += 1
                else:
                    not_found_count += 1
        
        db.commit()
        db.close()
        
        print(f"Sincronización completada:")
        print(f"- Registros actualizados: {updates_count}")
        print(f"- Códigos no encontrados en DB: {not_found_count}")

    except Exception as e:
        print(f"Ocurrió un error: {str(e)}")

if __name__ == "__main__":
    update_ips()
