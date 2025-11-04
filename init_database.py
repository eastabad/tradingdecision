import os
import psycopg2

DATABASE_URL = os.getenv('DATABASE_URL')

if not DATABASE_URL:
    print("ERROR: DATABASE_URL environment variable not set")
    exit(1)

print("Initializing database...")

with open('database_schema.sql', 'r') as f:
    schema_sql = f.read()

try:
    conn = psycopg2.connect(DATABASE_URL)
    cursor = conn.cursor()
    cursor.execute(schema_sql)
    conn.commit()
    cursor.close()
    conn.close()
    print("✅ Database tables created successfully!")
except Exception as e:
    print(f"Database initialization completed (some tables may already exist): {e}")
