import mysql.connector
import requests
import time
from mysql.connector import errorcode

DB_CONFIG = {
    'user': 'ghivoly1',
    'password': 'Pass',
    'host': '127.0.0.1',
    'port': 3305,
    'database': 'ghivoly1',
    'raise_on_warnings': False
}
# We use the TMDb API to fetch movie data.
API_KEY = "eca84022215ae8128372b7184e8a1183"
BASE_URL = "https://api.themoviedb.org/3"

#make sure we are getting json
HEADERS = {"accept": "application/json"}

# Number of movies to fetch from TMDb API (600 movies give us more than 5000 records)
MOVIES_TO_FETCH = 600

def get_db_connection():
    """return connection to the database."""
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except mysql.connector.Error as err:
        print(f"Error connecting to DB: {err}")
        exit(1)

def fetch_movie_details(movie_id):
    """Fetches general details about the given movie."""
    url = f"{BASE_URL}/movie/{movie_id}?api_key={API_KEY}&language=en-US"
    response = requests.get(url, headers=HEADERS)
    if response.status_code == 200:
        return response.json()
    return None

def fetch_movie_credits(movie_id):
    """Fetches the cast and credits for a given movie."""
    url = f"{BASE_URL}/movie/{movie_id}/credits?api_key={API_KEY}&language=en-US"
    response = requests.get(url, headers=HEADERS)
    if response.status_code == 200: #status code 200 means success
        return response.json()
    return None


def insert_data(cursor, movie_details, credits):
    """Inserts a single movie and its related data (Actors, Genres) into the DB."""

    # Insert movie, skip if exists (INSERT IGNORE)
    add_movie = ("INSERT IGNORE INTO Movies "
                 "(movie_id, title, release_date, original_language, overview, "
                 "popularity, vote_average, vote_count, budget, revenue) "
                 "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)")

    # in case the release date is not available, set it to NULL (to prevent errors)
    release_date = movie_details.get('release_date', None)
    if not release_date: release_date = None

    # create a tuple of values to insert into the table
    movie_data = (
        movie_details['id'],
        movie_details['title'],
        release_date,
        movie_details['original_language'],
        movie_details['overview'],
        movie_details['popularity'],
        movie_details['vote_average'],
        movie_details['vote_count'],
        movie_details.get('budget', 0),
        movie_details.get('revenue', 0)
    )
    cursor.execute(add_movie, movie_data)

    # Insert Genres and link them to the movie (movie_genre), skip if exists (INSERT IGNORE)
    add_genre = "INSERT IGNORE INTO Genres (genre_id, name) VALUES (%s, %s)"
    add_movie_genre = "INSERT IGNORE INTO Movie_Genres (movie_id, genre_id) VALUES (%s, %s)"

    for genre in movie_details.get('genres', []):
        #insert genre
        cursor.execute(add_genre, (genre['id'], genre['name']))
        #link genre to movie
        cursor.execute(add_movie_genre, (movie_details['id'], genre['id']))

    # Insert Actors and link them to the movie (movie_cast), skip if exists (INSERT IGNORE)
    add_actor = "INSERT IGNORE INTO Actors (actor_id, name, gender) VALUES (%s, %s, %s)"
    add_cast = ("INSERT IGNORE INTO Movie_Cast "
                "(movie_id, actor_id, character_name, cast_order) "
                "VALUES (%s, %s, %s, %s)")

    # We insert only the top 5 actors to avoid bloating the DB
    cast_list = credits.get('cast', [])[:5]
    for member in cast_list:
        #insert actor
        cursor.execute(add_actor, (member['id'], member['name'], member['gender']))
        #link actor to movie
        cursor.execute(add_cast, (
            movie_details['id'],
            member['id'],
            member['character'],
            member['order']
        ))


def main():
    """Main function to fetch and insert data from the TMDb API."""
    
    # connect to the database 
    cnx = get_db_connection()
    cursor = cnx.cursor()

    print("Starting data retrieval... This may take a few minutes.")
    
    # We count the number of movies we inserted and the page we're on.
    movies_inserted = 0
    page = 1

    # Keep fetching until we reach the asked number of movies, starting from the most popular
    while movies_inserted < MOVIES_TO_FETCH:
        # Get a list of popular movies (20 per page)
        discover_url = f"{BASE_URL}/discover/movie?api_key={API_KEY}&sort_by=popularity.desc&page={page}"
        response = requests.get(discover_url)

        if response.status_code != 200: #status code 200 means success
            print(f"Failed to fetch page {page}. Status: {response.status_code}")
            break

        # Get the list of the 20 movies on this page from the response.
        results = response.json().get('results', [])

        #loop through the movies on this page and fetch their details and cast (until we reach MOVIES_TO_FETCH)
        for movie_summary in results:
            if movies_inserted >= MOVIES_TO_FETCH:
                break

            movie_id = movie_summary['id']

            # Get general details
            details = fetch_movie_details(movie_id)
            if not details: continue

            # Get Cast
            credits = fetch_movie_credits(movie_id)
            if not credits: continue

            # Insert everything into the DB
            try:
                insert_data(cursor, details, credits)
                cnx.commit()  # Commit after every movie to save progress
                print(f"[{movies_inserted + 1}/{MOVIES_TO_FETCH}] Inserted: {details['title']}")
                movies_inserted += 1
            except mysql.connector.Error as err:
                print(f"Error inserting {details['title']}: {err}")

            #The API has a request limit so we make sure to not exceed it
            time.sleep(0.1)

        page += 1

    cursor.close()
    cnx.close()
    print("Data population complete!")


if __name__ == "__main__":
    main()
