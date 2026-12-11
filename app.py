"""Wedding invitation of Kinza Asghar & Moiz Shamshad (Flask).
All wedding details live in WEDDING below - edit here, nowhere else."""
import os, urllib.parse
from flask import Flask, render_template, request, redirect, send_from_directory

app = Flask(__name__)

HOST = "Mr. & Mrs. Rana M. Asghar"
WEDDING = {
    "bride": "Kinza", "bride_full": "Kinza Asghar",
    "groom": "Moiz", "groom_full": "Moiz Shamshad",
    "host": HOST,
    "looking_forward": ["Mr. & Mrs. Muhammad Samar", "Muhammad Umar Asghar"],
    "contacts": [("0335-6626288", "923356626288"), ("0303-7172302", "923037172302")],
    # Functions are shown in this order. The first one opens first.
    "functions": [
        {   # >>> EDIT THESE MEHNDI DETAILS (date, time, venue are SAMPLE values) <<<
            "key": "mehndi", "emoji": "🌿", "title": "Mehndi", "tag": "Mehndi Night",
            "invite": f"{HOST} request the pleasure of your company at the Mehndi of their beloved daughter",
            "date_text": "Friday, 1 January 2027",
            "iso": "2027-01-01T19:00:00+05:00",
            "events": [("Starts at", "07:00 PM")],
            "venue": "Zainab Marquee",
            "address": "Gujranwala",
            "maps": "https://maps.app.goo.gl/xnxSEjXmQy75Yjp6A?g_st=ic",
        },
        {
            "key": "wedding", "emoji": "💍", "title": "Wedding", "tag": "Wedding Ceremony",
            "invite": f"{HOST} solicit your blessings & cordially invite your gracious presence on the occasion of the Wedding Ceremony of their beloved daughter",
            "date_text": "Saturday, 2 January 2027",
            "iso": "2027-01-02T19:00:00+05:00",
            "events": [("Arrival of Guest", "07:00 PM"), ("Dinner", "08:00 PM"), ("Rukhsati", "09:00 PM")],
            "venue": "Azaan Marquee",
            "address": "Kacha Eminabad Road, Sehansra Goraya, Gujranwala",
        },
    ],
}

def base_url():
    host = request.headers.get("X-Forwarded-Host", request.host)
    scheme = "http" if host.startswith(("localhost", "127.")) else "https"
    return f"{scheme}://{host}"

@app.route("/")
def home():
    return redirect("/c")

@app.route("/c")
def card():
    guest = request.args.get("g", "").strip()[:60]
    w = dict(WEDDING)
    w["functions"] = []
    for f in WEDDING["functions"]:
        f = dict(f)
        if not f.get("maps"):
            f["maps"] = ("https://www.google.com/maps/search/?api=1&query=" +
                         urllib.parse.quote(f"{f['venue']} {f['address']}")) if f["address"] else ""
        w["functions"].append(f)
    title = f"{guest}, you are invited 💌" if guest else "You are invited 💌"
    desc = f"{w['bride']} & {w['groom']} · Mehndi & Wedding · " + " / ".join(f["date_text"] for f in w["functions"])
    return render_template("card.html", W=w, guest=guest, title=title, desc=desc, base=base_url())

@app.route("/admin")
def admin():
    return render_template("maker.html", W=WEDDING)

@app.route("/<path:name>")           # lets og.jpg etc. work locally (Vercel serves /public itself)
def public_files(name):
    return send_from_directory(os.path.join(os.path.dirname(__file__), "public"), name)

if __name__ == "__main__":
    app.run(debug=True)