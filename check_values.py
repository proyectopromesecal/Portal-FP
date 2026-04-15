from backend.database import engine
from sqlalchemy import text

def check_distinct_values():
    with engine.connect() as conn:
        print("--- DISTINCT REGIONS ---")
        regions = conn.execute(text("SELECT DISTINCT region FROM farmacias")).fetchall()
        for r in regions:
            print(f"'{r[0]}'")

        print("\n--- DISTINCT PROVINCIAS ---")
        provincias = conn.execute(text("SELECT DISTINCT provincia FROM farmacias")).fetchall()
        for p in provincias:
            print(f"'{p[0]}'")

if __name__ == "__main__":
    check_distinct_values()
