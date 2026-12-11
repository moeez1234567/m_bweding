"""Make one video per guest. Put guest names in guests.txt (one per line), then run:  python3 make_videos.py"""
import subprocess, re
for name in [l.strip() for l in open('guests.txt', encoding='utf-8') if l.strip()]:
    out = re.sub(r'[^A-Za-z0-9]+', '_', name).strip('_') + '.mp4'
    subprocess.run(['python3', 'make_invite_video.py', '--guest', name, '--groom', 'Kinza', '--bride', 'Moiz',
        '--host', 'Mr. & Mrs. Rana M. Asghar', '--date', 'Saturday, 2 January 2027', '--time', '7:00 PM',
        '--venue', 'Azaan Marquee', '--addr', 'Kacha Eminabad Road, Sehansra Goraya, Gujranwala',
        '--msg', 'Dinner 8:00 PM  ·  Rukhsati 9:00 PM', '--out', out], check=True)
