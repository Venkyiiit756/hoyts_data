import json
import os

def analyze_seats(seats_json):
    total = 0
    sold = 0
    available = 0
    def count_seat(seat):
        nonlocal total, sold, available
        if seat.get("typeId") == "gap":
            return
        if "group" in seat:
            for s in seat["group"]:
                count_seat(s)
            return
        total += 1
        if seat.get("sold"):
            sold += 1
        else:
            available += 1
    for row in seats_json["rows"]:
        for seat in row["seats"]:
            count_seat(seat)
    return total, sold, available

def main():
    # Load sessions for all cinemas for this movie
    with open("data/sessions_HO00010652.json") as f:
        sessions = json.load(f)
    out = []
    for session in sessions:
        sid = session["id"]
        cid = session["cinemaId"]
        seats_path = f"data/seats_{cid}_{sid}.json"
        if not os.path.exists(seats_path):
            continue
        with open(seats_path) as f:
            seats_json = json.load(f)
        total, sold, available = analyze_seats(seats_json)
        occupancy = sold / total if total else 0
        out.append({
            "sessionId": sid,
            "id": session.get("id"),
            "cinemaId": session.get("cinemaId"),
            "movieId": session.get("movieId"),
            "screenName": session.get("screenName"),
            "date": session.get("date"),
            "utcDate": session.get("utcDate"),
            "totalSeats": total,
            "availableSeats": available,
            "bookedSeats": sold,
            "occupancy": round(occupancy, 3)
        })
    with open("data/ticket_summary_HO00010652.json", "w") as f:
        json.dump(out, f, indent=2)
    print("Wrote data/ticket_summary_HO00010652.json")

if __name__ == "__main__":
    main()
