import os
from sqlalchemy import create_engine, text, inspect
from dotenv import load_dotenv

# Load env vars
load_dotenv()

# Get DB URL
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/book_summarizer_db")

def migrate():
    print(f"Connecting to {DATABASE_URL}...")
    try:
        engine = create_engine(DATABASE_URL)
        with engine.connect() as conn:
            # Check if column exists
            inspector = inspect(engine)
            columns = [c['name'] for c in inspector.get_columns('summaries')]
            
            if 'chunk_data' not in columns:
                print("Adding 'chunk_data' column to 'summaries' table...")
                conn.execute(text("ALTER TABLE summaries ADD COLUMN chunk_data TEXT"))
                conn.commit()
                print("Success! Schema updated.")
            else:
                print("'chunk_data' column already exists.")
                
    except Exception as e:
        print(f"Error during migration: {e}")
        print("Note: If you are using SQLite, the command might be different. This script targets PostgreSQL.")

if __name__ == "__main__":
    migrate()
