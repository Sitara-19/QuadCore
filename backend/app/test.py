
from backend.app.database import test_database_connection

try:
    if test_database_connection():
        print("MediScribe database connected successfully!")
except Exception as error:
    print("Database connection failed:")
    print(error)
