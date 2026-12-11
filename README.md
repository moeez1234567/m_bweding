# Kinza & Moiz - Wedding Invitation (Flask)

All details are in `app.py` (the WEDDING block). Change them there only.
The MEHNDI date, time and venue in app.py are SAMPLE values - edit them. When you add the Mehndi address, the Maps button appears by itself.

## Run on your computer
pip install -r requirements.txt
python app.py        # open http://localhost:5000/admin

## Put it online (free)
1. github.com -> New repository -> upload ALL files and folders (app.py, requirements.txt, templates/, public/, video-maker/) -> Commit.
2. vercel.com -> sign in with GitHub -> Add New -> Project -> choose the repo -> Deploy (default settings; Vercel detects Flask).
3. Open https://YOUR-SITE.vercel.app/admin  <- this is YOUR page. Add each guest (name + number), press Send.
   Guests only ever get https://YOUR-SITE.vercel.app/c?g=Name  (shows their name; the chat preview shows "Name, you are invited").

## Videos
video-maker/Usman_Bhai.mp4 is a sample. Put guest names in video-maker/guests.txt (one per line), then:
  cd video-maker && python3 make_videos.py
Needs Python 3, ffmpeg, Pillow, NumPy. Send each video from WhatsApp as a normal attachment.
(WhatsApp cannot play a video inside a link preview, and a website cannot send a video to a number by itself.)

## Notes
- Keep the /admin address private. WhatsApp caches previews; a new guest name gives a fresh preview.
- Replace public/og.jpg (1200x630) with a photo of you both if you like.
