import requests
import json
import pathlib
import time

BASE_SESSIONS_URL = "https://apim.hoyts.com.au/au/cinemaapi/api/sessions/"
HEADERS = {"Accept": "application/json"}
MOVIE_ID = "HO00010652"
DATA_DIR = "data"

# 1. Fetch all cinema IDs

def fetch_all_cinema_ids():
    url = BASE_SESSIONS_URL[:-1]  # Remove trailing slash to get all sessions
    r = requests.get(url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    sessions = r.json()
    cinema_ids = set()
    for s in sessions:
        cid = s.get("cinemaId")
        if cid:
            cinema_ids.add(cid)
    return sorted(cinema_ids)

# 2. For each cinema, fetch all sessions

def fetch_sessions_for_cinema(cinema_id):
    url = BASE_SESSIONS_URL + cinema_id
    r = requests.get(url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    return r.json()

# 3. For each session, if movieId matches, fetch seat data

def fetch_and_save_seats(cinema_id, session_id):
    seat_url = f"https://apim.hoyts.com.au/au/ticketing/api/v1/ticket/seats/{cinema_id}/{session_id}/"
    r = requests.get(seat_url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    data = r.json()
    pathlib.Path(DATA_DIR).mkdir(exist_ok=True)
    with open(f"{DATA_DIR}/seats_{cinema_id}_{session_id}.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Saved: {DATA_DIR}/seats_{cinema_id}_{session_id}.json")


def main():
    cinema_ids = fetch_all_cinema_ids()
    print(f"Found {len(cinema_ids)} cinemas: {cinema_ids}")
    all_sessions = []
    for cid in cinema_ids:
        print(f"Fetching sessions for cinema {cid}")
        try:
            sessions = fetch_sessions_for_cinema(cid)
        except Exception as e:
            print(f"Failed to fetch sessions for {cid}: {e}")
            continue
        for session in sessions:
            if session.get("movieId") == MOVIE_ID:
                all_sessions.append(session)
                sid = session["id"]
                try:
                    fetch_and_save_seats(cid, sid)
                    time.sleep(0.5)  # Be polite to API
                except Exception as e:
                    print(f"Failed to fetch seats for {cid} {sid}: {e}")
    # Save all sessions for this movie
    with open(f"{DATA_DIR}/sessions_{MOVIE_ID}.json", "w", encoding="utf-8") as f:
        json.dump(all_sessions, f, ensure_ascii=False, indent=2)
    print(f"Saved all sessions for movie {MOVIE_ID} to {DATA_DIR}/sessions_{MOVIE_ID}.json")

if __name__ == "__main__":
    main()
