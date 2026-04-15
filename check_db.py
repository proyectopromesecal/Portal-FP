from backend.database import engine
from sqlalchemy import text

def check_db():
    with engine.connect() as conn:
        res = conn.execute(text('SELECT TOP 5 * FROM farmacias'))
        print("Columns:", res.keys())
        for row in res:
            print(row)

if __name__ == "__main__":
    check_db()
