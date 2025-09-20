import requests
import pathlib
import json

CINEMA_SESSIONS_URL = "https://apim.hoyts.com.au/au/cinemaapi/api/sessions/WESCIN"
SEAT_API_TEMPLATE = "https://apim.hoyts.com.au/au/ticketing/api/v1/ticket/seats/WESCIN/{session_id}/"
MOVIE_ID = "HO00010652"
HEADERS = {"Accept": "application/json"}

def fetch_sessions():
    r = requests.get(CINEMA_SESSIONS_URL, headers=HEADERS, timeout=20)
    r.raise_for_status()
    return r.json()

def get_session_ids_for_movie(sessions, movie_id):
    return [s["id"] for s in sessions if s.get("movieId") == movie_id]

def fetch_and_save_seats(session_id):
    url = SEAT_API_TEMPLATE.format(session_id=session_id)
    r = requests.get(url, headers=HEADERS, timeout=20)
    r.raise_for_status()
    data = r.json()
    pathlib.Path("data").mkdir(exist_ok=True)
    with open(f"data/seats_{session_id}.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Saved: data/seats_{session_id}.json")

def main():
    sessions = fetch_sessions()
    session_ids = get_session_ids_for_movie(sessions, MOVIE_ID)
    print(f"Session IDs for movie {MOVIE_ID}: {session_ids}")
    for sid in session_ids:
        fetch_and_save_seats(sid)

if __name__ == "__main__":
    main()
