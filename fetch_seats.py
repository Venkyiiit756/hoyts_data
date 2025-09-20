import time, json, pathlib
import requests

URL = "https://apim.hoyts.com.au/au/ticketing/api/v1/ticket/seats/WESCIN/358979"

HEADERS = {
    "Accept": "application/json",
    # "Authorization": "Bearer <token>",  # if required
    # add any other headers the API expects
}

def fetch_with_retry(url, headers, tries=3, backoff=1.5, timeout=20):
    last_err = None
    for i in range(tries):
        try:
            r = requests.get(url, headers=headers, timeout=timeout)
            if r.status_code >= 500:
                raise RuntimeError(f"Server error {r.status_code}: {r.text[:200]}")
            r.raise_for_status()
            return r.json()
        except Exception as e:
            last_err = e
            time.sleep(backoff ** i)
    raise last_err

data = fetch_with_retry(URL, HEADERS)
pathlib.Path("data").mkdir(exist_ok=True)
with open("data/seats.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("Saved to data/seats.json")
