import os
import xml.etree.ElementTree as ET
from sqlalchemy.orm import Session
from backend.database import SessionLocal, engine
from backend.models import Farmacia, Base

def parse_kml(kml_file):
    tree = ET.parse(kml_file)
    root = tree.getroot()
    
    # KML namespaces
    ns = {'kml': 'http://www.opengis.net/kml/2.2'}
    
    placemarks = []
    
    for pm in root.findall('.//kml:Placemark', ns):
        name = pm.find('kml:name', ns)
        name_text = name.text if name is not None else "Sin nombre"
        
        # Check if it has a Point, else skip (could be a LineString or Polygon)
        point = pm.find('.//kml:Point/kml:coordinates', ns)
        if point is None:
            continue
            
        coords = point.text.strip().split(',') if point.text else [0, 0, 0]
        if len(coords) < 2:
            coords = [0, 0, 0]
            
        data_dict = {}
        extended_data = pm.find('kml:ExtendedData', ns)
        if extended_data is not None:
            for data in extended_data.findall('kml:Data', ns):
                data_name = data.get('name')
                value = data.find('kml:value', ns)
                if value is not None and value.text:
                    data_dict[data_name] = value.text
        
        # Coordinates priority: ExtendedData then Point
        try:
            lat_val = data_dict.get("Latitude")
            if lat_val:
                lat = float(lat_val)
            else:
                lat = float(coords[1])
                
            lon_val = data_dict.get("Longitude")
            if lon_val:
                lon = float(lon_val)
            else:
                lon = float(coords[0])
        except (ValueError, IndexError, TypeError):
            print(f"Error parseando coordenadas para: {name_text}")
            continue
            
        # Map to our model
        farmacia_data = {
            "nombre": name_text,
            "direccion": data_dict.get("DIRECCION") or data_dict.get("DIRECCIÓN") or "Sin dirección",
            "latitud": lat,
            "longitud": lon,
            "categoria": "", # Dejar en blanco como se solicitó
            "region": data_dict.get("REGION", ""),
            "municipio": data_dict.get("PROVINCIA", ""), # Usar PROVINCIA tal cual viene en el KML
            "contacto": data_dict.get("FLOTA FP", ""),
            "codigo": data_dict.get("NUEVO CODIGO") or data_dict.get("CODIGO", "")
        }
        
        placemarks.append(farmacia_data)
        
    return placemarks

def import_to_db(farmacias):
    db = SessionLocal()
    try:
        # Clear existing data as requested
        print("Limpiando base de datos...")
        db.query(Farmacia).delete()
        db.commit()
        
        count = 0
        for f_data in farmacias:
            # Check if already exists by code to avoid duplicates
            existing = None
            if f_data["codigo"]:
                existing = db.query(Farmacia).filter(Farmacia.codigo == f_data["codigo"]).first()
            
            if not existing:
                farmacia = Farmacia(**f_data)
                db.add(farmacia)
                count += 1
            else:
                # Update existing if needed
                existing.nombre = f_data["nombre"]
                existing.direccion = f_data["direccion"]
                existing.latitud = f_data["latitud"]
                existing.longitud = f_data["longitud"]
                existing.categoria = f_data["categoria"]
                existing.region = f_data["region"]
                existing.municipio = f_data["municipio"]
                existing.contacto = f_data["contacto"]
                # existing.codigo = f_data["codigo"]
        
        db.commit()
        print(f"Importados/Actualizados {len(farmacias)} registros. ({count} nuevos)")
    except Exception as e:
        db.rollback()
        print(f"Error al importar: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    kml_path = "map_data.kml"
    if os.path.exists(kml_path):
        print(f"Leyendo {kml_path}...")
        farmacias = parse_kml(kml_path)
        print(f"Encontradas {len(farmacias)} farmacias.")
        import_to_db(farmacias)
    else:
        print(f"No se encontró el archivo {kml_path}")
