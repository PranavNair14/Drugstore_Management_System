import mysql.connector

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",                # replace if different
        password="123456789",   # your MySQL password
        database="drugstore_db"     # your DB name
    )

# Optional quick test
if __name__ == "__main__":
    conn = get_db_connection()
    print(conn)
