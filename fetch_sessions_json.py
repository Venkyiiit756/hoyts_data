import requests
import json

CINEMA_SESSIONS_URL = "https://apim.hoyts.com.au/au/cinemaapi/api/sessions/WESCIN"
HEADERS = {"Accept": "application/json"}

r = requests.get(CINEMA_SESSIONS_URL, headers=HEADERS, timeout=20)
r.raise_for_status()
sessions = r.json()
with open("data/sessions.json", "w") as f:
    json.dump(sessions, f, indent=2)
print("Saved data/sessions.json")
