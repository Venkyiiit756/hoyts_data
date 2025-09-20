import requests
import json

CINEMA_SESSIONS_URL = "https://apim.hoyts.com.au/au/cinemaapi/api/sessions/WESCIN"

HEADERS = {
    "Accept": "application/json",
}

def fetch_sessions(url, headers):
    r = requests.get(url, headers=headers, timeout=20)
    r.raise_for_status()
    return r.json()

def extract_movie_ids(sessions_data):
    ids = set()
    for session in sessions_data:
        movie_id = session.get("movieId")
        if movie_id:
            ids.add(movie_id)
    return list(ids)

def extract_session_ids_for_movie(sessions_data, movie_id):
    session_ids = []
    for session in sessions_data:
        if session.get("movieId") == movie_id:
            session_ids.append(session.get("id"))
    return session_ids

def main():
    data = fetch_sessions(CINEMA_SESSIONS_URL, HEADERS)
    movie_ids = extract_movie_ids(data)
    print("Found movieIds:", movie_ids)
    for movie_id in movie_ids:
        session_ids = extract_session_ids_for_movie(data, movie_id)
        print(f"\nMovieId: {movie_id}")
        print("Session seat APIs:")
        for sid in session_ids:
            print(f"https://apim.hoyts.com.au/au/ticketing/api/v1/ticket/seats/WESCIN/{sid}/")

if __name__ == "__main__":
    main()
