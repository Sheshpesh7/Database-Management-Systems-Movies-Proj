import queries_db_script as db


def main():
    print("Starting queries execution...")


    print("\n--- Queries ---")

    # Find movies about "Fish"
    db.query_1("Fish")

    # Find movies that are Action AND Comedy, but NOT Horror
    db.query_2(["Action", "Comedy"], ["Horror"])

    # Find movies about "Future" but exclude "Robot"
    db.query_3("future", "robot")

    # Find "Animation" movies rated 8 or higher
    db.query_4("Animation", 8)

    # Compare stats for all actors named "Chris"
    db.query_5("Chris")


if __name__ == "__main__":
    main()