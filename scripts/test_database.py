
from sqlalchemy import text

from backend.app.db.session import engine

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version()"))
        version = result.scalar()

        print("Successfully connected to PostgreSQL!")
        print("Database:", engine.url.database)
        print("PostgreSQL version:", version)

except Exception as error:
    print("Database connection failed!")
    print("Error:", error)

finally:
    engine.dispose()
