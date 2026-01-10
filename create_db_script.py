import mysql.connector
from mysql.connector import errorcode

DB_CONFIG = {
    'user': 'ghivoly1',
    'password': 'Pass',
    'host': '127.0.0.1',
    'port': 3305,
    'database': 'ghivoly1',
    'raise_on_warnings': True
}

DB_NAME = 'ghivoly1'

TABLES = {}


# Movies Table
TABLES['Movies'] = (
    "CREATE TABLE Movies ("
    "  movie_id int(11) NOT NULL,"
    "  title varchar(255) NOT NULL,"
    "  release_date DATE,"
    "  original_language varchar(10),"
    "  overview TEXT,"
    "  popularity FLOAT,"
    "  vote_average FLOAT,"
    "  vote_count int(11),"
    "  budget bigint(20),"
    "  revenue bigint(20),"
    "  PRIMARY KEY (movie_id),"
    "  FULLTEXT KEY idx_ft_title_overview (title, overview),"
    "  INDEX idx_rating (vote_average),"
    "  INDEX idx_release (release_date)"
    ") ENGINE=InnoDB")

# Genres Table
TABLES['Genres'] = (
    "CREATE TABLE Genres ("
    "  genre_id int(11) NOT NULL,"
    "  name varchar(100) NOT NULL,"
    "  PRIMARY KEY (genre_id)"
    ") ENGINE=InnoDB")

# Movie_Genres Table
TABLES['Movie_Genres'] = (
    "CREATE TABLE Movie_Genres ("
    "  movie_id int(11) NOT NULL,"
    "  genre_id int(11) NOT NULL,"
    "  PRIMARY KEY (movie_id, genre_id),"
    "  FOREIGN KEY (movie_id) REFERENCES Movies (movie_id) ON DELETE CASCADE,"
    "  FOREIGN KEY (genre_id) REFERENCES Genres (genre_id) ON DELETE CASCADE"
    "  INDEX idx_mg_genre (genre_id)"
    ") ENGINE=InnoDB")

# Actors Table
TABLES['Actors'] = (
    "CREATE TABLE Actors ("
    "  actor_id int(11) NOT NULL,"
    "  name varchar(255) NOT NULL,"
    "  gender int(1),"
    "  PRIMARY KEY (actor_id),"
    "  INDEX idx_actor_name (name)"
    ") ENGINE=InnoDB")

# Movie_Cast Table
TABLES['Movie_Cast'] = (
    "CREATE TABLE Movie_Cast ("
    "  movie_id int(11) NOT NULL,"
    "  actor_id int(11) NOT NULL,"
    "  character_name varchar(255),"
    "  cast_order int(11),"
    "  PRIMARY KEY (movie_id, actor_id),"
    "  FOREIGN KEY (movie_id) REFERENCES Movies (movie_id) ON DELETE CASCADE,"
    "  FOREIGN KEY (actor_id) REFERENCES Actors (actor_id) ON DELETE CASCADE"
    "  INDEX idx_cast_actor (actor_id)"
    ") ENGINE=InnoDB")



def create_database(cursor):
    """Creates the database if it doesn't exist, (using utf8 encoding so we can prevent charset errors)."""
    try:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} DEFAULT CHARACTER SET 'utf8'")
        print(f"Database {DB_NAME} created successfully.")
    except mysql.connector.Error as err:
        print(f"Failed to create database: {err}")
        exit(1)

def create_tables(cursor):
    """Create the tables in the database."""
    #Use the database, if it exists, otherwise create it.
    try:
        cursor.execute(f"USE {DB_NAME}")
    except mysql.connector.Error as err:
        print(f"Database {DB_NAME} does not exist. Attempting to create...")
        create_database(cursor)
        cursor.execute(f"USE {DB_NAME}")

    # loop through tables and create them if they don't exist.
    for table_name in TABLES:
        table_description = TABLES[table_name]
        try:
            print(f"Creating table {table_name}: ", end='')
            cursor.execute(table_description)
            print("OK")
        except mysql.connector.Error as err:
            if err.errno == errorcode.ER_TABLE_EXISTS_ERROR:
                print("already exists.")
            else:
                print(err.msg)


def main():
    cnx = None
    cursor = None
    #connect to the database and create tables
    try:
        cnx = mysql.connector.connect(**DB_CONFIG)
        cursor = cnx.cursor()
        create_tables(cursor)
    except mysql.connector.Error as err:
        print(f"Connection Error: {err}")
    finally:
        if cursor: cursor.close()
        if cnx: cnx.close()

if __name__ == "__main__":
    main()