from sqlalchemy import text
from database import engine

with engine.begin() as connection:
    connection.execute(
        text("""
        ALTER TABLE products
        ADD COLUMN price NUMERIC(10,2) NOT NULL
        """)
    )

print("Price column added successfully!")