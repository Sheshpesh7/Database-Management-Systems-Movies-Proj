import mysql.connector

DB_CONFIG = {
    'user': 'ghivoly1',
    'password': 'Pass',
    'host': '127.0.0.1',
    'port': 3305,
    'database': 'ghivoly1',
    'raise_on_warnings': True
}


def main():
    cnx = None
    try:
        cnx = mysql.connector.connect(**DB_CONFIG)
        cursor = cnx.cursor()

        print("--- Checking Tables ---")
        cursor.execute("SHOW TABLES")
        tables = [table[0] for table in cursor.fetchall()]

        if not tables:
            print("No tables found! Did you run create_db_script.py?")
            return

        total_records = 0
        print(f"Found {len(tables)} tables: {tables}\n")

        print(f"{'Table Name':<20} | {'Row Count'}")
        print("-" * 35)

        for table in tables:
            cursor.execute(f"SELECT COUNT(*) "
                           f"FROM {table}")
            count = cursor.fetchone()[0]
            print(f"{table:<20} | {count}")
            total_records += count

        print("-" * 35)
        print(f"TOTAL RECORDS: {total_records}")

        # 3. Validation Logic
        if total_records >= 5000:
            print("\nSUCCESS: You meet the >5,000 records requirement.")
        else:
            print(f"\nWARNING: You have {total_records} records. You need 5,000+.")

    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        if cursor: cursor.close()
        if cnx: cnx.close()


if __name__ == "__main__":
    main()