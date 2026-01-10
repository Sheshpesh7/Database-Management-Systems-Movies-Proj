

import mysql.connector
from create_db_script import DB_CONFIG


def wipe_tables():
    try:
        # Connect to the database
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # Turn off foreign key checks so we can delete in any order
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")

        # Get list of all tables
        cursor.execute("SHOW TABLES;")
        tables = cursor.fetchall()

        if not tables:
            print("Database is already empty.")
        else:
            for (table_name,) in tables:
                print(f"Dropping table {table_name}...")
                cursor.execute(f"DROP TABLE IF EXISTS {table_name};")
            print("All tables deleted.")

        # Re-enable checks
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
        conn.close()

    except mysql.connector.Error as err:
        print(f"Error: {err}")


if __name__ == "__main__":
    wipe_tables()