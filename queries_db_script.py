
import mysql.connector

# CONFIGURATION
DB_CONFIG = {
    'user': 'ghivoly1',
    'password': 'Pass',
    'host': '127.0.0.1',
    'port': 3305,
    'database': 'ghivoly1',
    'raise_on_warnings': True
}
# connect to the database
def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

def query_1(search_term):
    """Search for movies matching the given search term, its search both in title and overview."""
    conn = get_connection()
    cursor = conn.cursor()
    print(f"\n--- Query 1: Searching for '{search_term}' ---")
    # we search both in title and overview
    sql = ("SELECT "
           "title, overview "
           "FROM Movies "
           "WHERE "
           "MATCH(title, overview) AGAINST (%s IN NATURAL LANGUAGE MODE) "
           "LIMIT 3")
    cursor.execute(sql, (search_term,))
    # print name and snippet of the overview of the first 3 results.
    for row in cursor.fetchall():
        print(f"Found: {row[0]}")
        overview = row[1] or "" # handle NULL overviews
        print(f"Snippet: ...{overview[:60]}...")
    cursor.close()
    conn.close()


def query_2(include_genres, exclude_genres=[]):
    """Find movies that contain all the genres in the INCLUDE list, but none of the genres in the EXCLUDE list."""
    if not include_genres:
        print("Include list must not be empty.")
        return
    conn = get_connection()
    cursor = conn.cursor()

    #print the included and excluded genres for clarity
    inc_str = ", ".join(include_genres)
    exc_str = ", ".join(exclude_genres) if exclude_genres else "None"
    print(f"\n--- Query 2: Include [{inc_str}] | Exclude [{exc_str}] ---")

    # create string of placeholders for the INCLUDE list
    in_placeholders = ','.join(['%s'] * len(include_genres))

    # Find movies matching the INCLUDES
    query = f"""
    SELECT 
    m.title, GROUP_CONCAT(g.name SEPARATOR ', ') as genres
    FROM 
    Movies m
    JOIN Movie_Genres mg ON m.movie_id = mg.movie_id
    JOIN Genres g ON mg.genre_id = g.genre_id
    WHERE 
    g.name IN ({in_placeholders})
    """

    params = list(include_genres)

    # If the exclude list is not empty, add a subquery to filter out movies with excluded genres
    if exclude_genres:
        ex_placeholders = ','.join(['%s'] * len(exclude_genres))

        #Find all movie_ids that contain the "Forbidden" genres
        exclusion_clause = f"""
        AND m.movie_id NOT IN (
            SELECT 
            mg2.movie_id 
            FROM 
            Movie_Genres mg2
            JOIN Genres g2 ON mg2.genre_id = g2.genre_id
            WHERE 
            g2.name IN ({ex_placeholders})
        )
        """
        query += exclusion_clause
        params.extend(exclude_genres)

    # We group by movie and ensure it has exactly the number of 'include' genres required, we also limit the results to 10.
    query += """
    GROUP BY m.movie_id
    HAVING COUNT(DISTINCT g.name) = %s
    LIMIT 10;
    """
    params.append(len(include_genres))

    cursor.execute(query, tuple(params))
    results = cursor.fetchall()

    if not results:
        print("No movies found matching that specific combination.")

    # Print the results
    for row in results:
        print(f"Movie: {row[0]} | Genres: {row[1]}") #to make sure we got the right genres

    cursor.close()
    conn.close()


def query_3(must_include, must_exclude):
    """Find movies that contain the MUST INCLUDE keyword, but do not contain the MUST EXCLUDE keyword.
     limited to 5 results."""
    conn = get_connection()
    cursor = conn.cursor()

    print(f"\n--- Query 3: Text must have '{must_include}' but NO '{must_exclude}' ---")

    # create a boolean search string with the + operator for MUST INCLUDE and - operator for MUST EXCLUDE
    search_string = f"+{must_include} -{must_exclude}"


    sql = """
    SELECT title, overview 
    FROM Movies 
    WHERE MATCH(title, overview) AGAINST (%s IN BOOLEAN MODE)
    LIMIT 5
    """

    cursor.execute(sql, (search_string,))
    results = cursor.fetchall()

    if not results:
        print("No matches found.")

    # Print the Title and a snippet of the Overview
    for row in results:
        print(f"Title: {row[0]}")
        # Print a small snippet to prove the keyword is there
        snippet = row[1] or "" # handle NULL
        print(f"Snippet: ...{snippet[:60]}...")
        print("-" * 30)

    cursor.close()
    conn.close()


def query_4(genre_name, min_rating):
    """Find all the movies in the database with the given genre name and rating >= min_rating. Limited to top 50 results."""
    conn = get_connection()
    cursor = conn.cursor()

    print(f"\n--- Query 4: '{genre_name}' Movies with Rating >= {min_rating} ---")


    query = """
    SELECT 
    m.title, m.vote_average, m.overview
    FROM 
    Movies m
    JOIN Movie_Genres mg ON m.movie_id = mg.movie_id
    JOIN Genres g ON mg.genre_id = g.genre_id
    WHERE 
    g.name = %s AND m.vote_average >= %s
    ORDER BY m.vote_average DESC
    LIMIT 50;
    """

    cursor.execute(query, (genre_name, min_rating))
    results = cursor.fetchall()

    if not results:
        print(f"No {genre_name} movies found with rating >= {min_rating}")
        cursor.close()
        conn.close()
        return


    # Print the Title, Rating and snippet of the Overview
    print(f"{'Title':<35} | {'Rating':<6} | {'Snippet'}")
    print("-" * 80)

    for row in results:
        title = row[0]
        rating = row[1]
        overview = row[2]

        # in cases where overview might be empty (None)
        if overview is None:
            snippet = ""
        else:
            snippet = overview[:50].replace('\n', ' ') + "..."

        print(f"{title[:35]:<35} | {rating:<6.2f} | {snippet}")

    cursor.close()
    conn.close()


def query_5(partial_name):
    """Find the top 10 actors with the highest average rating for movies matching the given partial name."""
    conn = get_connection()
    cursor = conn.cursor()

    print(f"\n--- Query 5: Analyzing Actors matching '{partial_name}' ---")

    # We join Actors to Movies via Movie_Cast and filter by name, then GROUP BY actor_id to calculate stats per person.
    # then we ORDER BY the avg_rating we got (DESC) to get the top 10.
    query = """
    SELECT 
    a.name, COUNT(m.movie_id) as movie_count, AVG(m.vote_average) as avg_rating
    FROM 
    Actors a
    JOIN Movie_Cast mc ON a.actor_id = mc.actor_id
    JOIN Movies m ON mc.movie_id = m.movie_id
    WHERE 
    a.name LIKE %s
    GROUP BY a.actor_id, a.name
    ORDER BY avg_rating DESC
    LIMIT 10;
    """

    # we use % to allow partial matches
    search_term = f"%{partial_name}%"

    cursor.execute(query, (search_term,))
    results = cursor.fetchall()

    if not results:
        print("No actors found.")

    # Print the actor name, number of movies and average rating
    print(f"{'Actor Name':<25} | {'Movies':<8} | {'Avg Rating'}")
    print("-" * 50)
    for row in results:
        # row[0]=Name, row[1]=Count, row[2]=AvgRating
        print(f"{row[0]:<25} | {row[1]:<8} | {row[2]:.2f}")

    cursor.close()
    conn.close()