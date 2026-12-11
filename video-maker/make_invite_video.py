#!/usr/bin/env python3
"""Wedding invitation video maker.
Usage: python3 make_invite_video.py --guest "Usman Bhai" --groom Ahmed --bride Ayesha \
  --date "Saturday, 20 December 2026" --time "7:00 PM" --venue "Royal Marquee" \
  --addr "GT Road, Gujranwala" --msg "Your presence will make our day complete." --out invite.mp4"""
import argparse, math, random, subprocess, textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

p = argparse.ArgumentParser()
p.add_argument('--guest', default='Usman Bhai'); p.add_argument('--groom', default='Ahmed'); p.add_argument('--bride', default='Ayesha')
p.add_argument('--date', default='Saturday, 20 December 2026'); p.add_argument('--time', default='7:00 PM')
p.add_argument('--venue', default='Royal Marquee'); p.add_argument('--addr', default='GT Road, Gujranwala')
p.add_argument('--msg', default='Your presence will make our day complete.'); p.add_argument('--host', default='')
p.add_argument('--out', default='invite.mp4')
A = p.parse_args()

W, H, FPS, DUR = 720, 1280, 30, 14.0
N = int(FPS * DUR)
WINE, WINE2, GOLD, GOLD2, IVORY, ROSE, INK, WINEL = (58,13,26),(90,20,40),(217,176,104),(243,220,160),(247,237,218),(201,80,107),(43,10,20),(122,31,56)
ease = lambda t: 1-(1-max(0,min(1,t)))**3
eio = lambda t: (lambda t: t*t*(3-2*t))(max(0,min(1,t)))
def font(f, size, w=None):
    ft = ImageFont.truetype(f, size)
    if w:
        try: ft.set_variation_by_axes([w])
        except Exception: pass
    return ft
GV = lambda s: font('GreatVibes.ttf', s)
CI = lambda s, w=500: font('CormI.ttf', s, w)
CR = lambda s, w=600: font('Corm.ttf', s, w)
JO = lambda s, w=400: font('Jost.ttf', s, w)

# ---------- background ----------
yy, xx = np.mgrid[0:H, 0:W]
d = np.sqrt(((xx-W/2)/W)**2 + ((yy-H*0.38)/H)**2)
t = np.clip(d/0.75, 0, 1)[..., None]
bg = (np.array(WINE2)*(1-t) + np.array(WINE)*t*0.85).astype(np.uint8)
BG = Image.fromarray(bg, 'RGB')

# ---------- helpers ----------
def heart_pts(cx, cy, s):
    pts = []
    for i in range(60):
        a = i/60*2*math.pi
        pts.append((cx+s*16*math.sin(a)**3, cy-s*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))))
    return pts
def text_layer(txt, fnt, fill, w=560, wrap=None, spacing=8):
    if wrap: txt = '\n'.join(textwrap.wrap(txt, wrap))
    im = Image.new('RGBA', (w, 400), (0,0,0,0)); dr = ImageDraw.Draw(im)
    dr.multiline_text((w/2, 4), txt, font=fnt, fill=fill, anchor='ma', align='center', spacing=spacing)
    bb = im.getbbox() or (0,0,1,1)
    return im.crop((0, 0, w, min(400, bb[3]+8)))
def paste(base, layer, x, y, a=1.0):
    if a <= 0: return
    if a < 1:
        layer = layer.copy(); al = layer.getchannel('A').point(lambda v: int(v*a)); layer.putalpha(al)
    base.paste(layer, (int(x), int(y)), layer)

# ---------- card ----------
CW, CH = 600, 1060
CX0, CY0 = (W-CW)//2, 110
card = Image.new('RGBA', (CW+80, CH+80), (0,0,0,0))
sh = Image.new('RGBA', card.size, (0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((40,56,40+CW,56+CH), 14, fill=(0,0,0,170))
card.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
cd = ImageDraw.Draw(card)
cd.rounded_rectangle((40,40,40+CW,40+CH), 12, fill=IVORY)
cd.rounded_rectangle((56,56,40+CW-16,40+CH-16), 8, outline=GOLD, width=3)
cd.rounded_rectangle((68,68,40+CW-28,40+CH-28), 6, outline=GOLD, width=1)
# corner flourishes
for (cx_,cy_) in [(90,90),(40+CW-50,90),(90,40+CH-50),(40+CW-50,40+CH-50)]:
    cd.ellipse((cx_-5,cy_-5,cx_+5,cy_+5), fill=GOLD)
CARD = card

# ---------- text items (relative to card) ----------
items = []  # (layer, y, kind)
y = 112
def add(layer, gap=18, kind='n'):
    global y
    items.append((layer, y, kind)); y += layer.height + gap
add(text_layer('Dear', CI(40), WINEL), 4)
add(text_layer(A.guest, GV(80), WINE2, wrap=16, spacing=0), 10)
inv = (A.host + ' joyfully invite you to celebrate the wedding of') if A.host else 'With joy in our hearts, we invite you to celebrate the wedding of'
add(text_layer(inv, CI(32), INK, w=500, wrap=36, spacing=4), 6)
# gold gradient names
def gold_mask(txt, size):
    m = text_layer(txt, GV(size), (255,255,255,255), w=560, wrap=14, spacing=0); return m
add(gold_mask(A.groom, 92), -10, 'gold')
HEART_Y = y
items.append((None, y, 'heart')); y += 44
add(gold_mask(A.bride, 92), 14, 'gold')
add(text_layer(A.date, CR(42), INK, w=560, wrap=32), 2)
add(text_layer('at ' + A.time, JO(28, 300), INK), 12)
add(text_layer(A.venue, CR(46, 700), WINEL, wrap=24), 2)
add(text_layer(A.addr, JO(24, 300), INK, w=480, wrap=36), 10)
if A.msg: add(text_layer(A.msg, CI(30), INK, w=500, wrap=38, spacing=4), 0)
used = y - 112
shift = max(0, (CH - 2*90 - used)//2) + 8
print('content height', used, 'of', CH-140)
items = [(l, yy_+shift, k) for (l, yy_, k) in items]
GOLDGRAD = Image.fromarray(np.tile(((np.sin(np.linspace(0, 4*math.pi, 1120))*0.5+0.5)[None,:,None]*np.array([226,185,100]) + (1-(np.sin(np.linspace(0, 4*math.pi, 1120))*0.5+0.5)[None,:,None])*np.array([140,98,28])).astype(np.uint8), (200,1,1)), 'RGB')
def gold_text(mask, off):
    g = GOLDGRAD.crop((off%560, 0, off%560+560, 200)).resize((560, mask.height)) if mask.height != 200 else GOLDGRAD.crop((off%560,0,off%560+560,200))
    out = Image.new('RGBA', mask.size, (0,0,0,0)); out.paste(g, (0,0), mask.getchannel('A')); return out

# ---------- envelope ----------
EW, EH = 480, 310
EX, EY = (W-EW)//2, 500
FLAP_H = 190
def draw_env_back():
    im = Image.new('RGBA', (EW, EH), (0,0,0,0)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0,0,EW,EH), 8, fill=(122,31,56)); return im
def draw_env_front():
    im = Image.new('RGBA', (EW, EH), (0,0,0,0)); dr = ImageDraw.Draw(im)
    dr.polygon([(0,0),(EW/2,EH*0.58),(0,EH)], fill=(140,42,69))
    dr.polygon([(EW,0),(EW/2,EH*0.58),(EW,EH)], fill=(140,42,69))
    dr.polygon([(0,EH),(EW/2,EH*0.5),(EW,EH)], fill=(160,51,82))
    return im
ENV_BACK, ENV_FRONT = draw_env_back(), draw_env_front()
def flap_img(f):  # f 0 closed ... 1 open
    im = Image.new('RGBA', (EW, EH+FLAP_H), (0,0,0,0)); dr = ImageDraw.Draw(im)
    k = math.cos(f*math.pi); apex = EH*0.0 + FLAP_H*k + FLAP_H  # y within image; top edge at y=FLAP_H
    col = (176,64,95) if f < 0.5 else (110,28,50)
    dr.polygon([(0,FLAP_H),(EW,FLAP_H),(EW/2, FLAP_H+ (EH*0.58)*k)], fill=col)
    return im

def seal_img(s=1.0, pulse=0):
    S = 300; im = Image.new('RGBA', (S,S), (0,0,0,0)); dr = ImageDraw.Draw(im)
    r = 34*s*(1+pulse)
    for i in range(int(r),0,-1):
        k = i/r; c = tuple(int(a*k+b*(1-k)) for a,b in zip((167,124,51),(243,220,160)))
        dr.ellipse((S/2-i+ (1-k)*8, S/2-i+(1-k)*8, S/2+i+(1-k)*8, S/2+i+(1-k)*8), fill=c) if False else dr.ellipse((S/2-i, S/2-i, S/2+i, S/2+i), fill=c)
    dr.polygon(heart_pts(S/2, S/2+2, 0.9*s*(1+pulse)), fill=WINE)
    return im

# ---------- particles ----------
random.seed(7)
sparks = []
for _ in range(110):
    a = random.uniform(0, 6.283); sp = random.uniform(3, 14)
    sparks.append([W/2, EY+EH*0.30, math.cos(a)*sp, math.sin(a)*sp-4, random.uniform(2,5), random.uniform(0.8,1.6)])
petals = [dict(x=random.uniform(0,W), y=random.uniform(-H,0), vx=random.uniform(-.7,.7), vy=random.uniform(2.2,4.2),
               r=random.uniform(9,17), rot=random.uniform(0,6.28), vr=random.uniform(-.07,.07), sw=random.uniform(0,6.28),
               c=random.choice([(201,80,107),(232,137,158),(190,60,90),(245,170,185)]), t0=random.uniform(3.4,8.5)) for _ in range(42)]
dust = [(random.uniform(0,W), random.uniform(0,H), random.uniform(1,2.6), random.uniform(0,6.28)) for _ in range(60)]
SS = 2
def fx_layer(tm):
    im = Image.new('RGBA', (W*SS, H*SS), (0,0,0,0)); dr = ImageDraw.Draw(im)
    for (x,y_,r,ph) in dust:
        a = int(70*(0.5+0.5*math.sin(tm*1.3+ph)))
        dr.ellipse(((x-r)*SS,(y_-r+math.sin(tm*.5+ph)*8)*SS,(x+r)*SS,(y_+r+math.sin(tm*.5+ph)*8)*SS), fill=(243,220,160,a))
    tb = tm-2.0
    if tb > 0:
        for s in sparks:
            life = s[5]
            if tb > life: continue
            x = s[0]+s[2]*tb*FPS*0.5; yv = s[1]+s[3]*tb*FPS*0.5+0.5*14*tb*tb*FPS*0.1
            a = int(255*(1-tb/life)); r = s[4]*(1-0.5*tb/life)
            dr.ellipse(((x-r)*SS,(yv-r)*SS,(x+r)*SS,(yv+r)*SS), fill=(243,220,160,a))
            dr.ellipse(((x-r*2)*SS,(yv-r*2)*SS,(x+r*2)*SS,(yv+r*2)*SS), fill=(243,220,160,a//5))
    for pt in petals:
        if tm < pt['t0']: continue
        k = tm-pt['t0']
        x = pt['x']+pt['vx']*k*FPS*.5+math.sin(pt['sw']+k*1.6)*40
        yv = (-30+pt['vy']*k*FPS*.5) % (H+80) - 30
        rot = pt['rot']+pt['vr']*k*FPS; sq = 0.35+0.65*abs(math.sin(pt['sw']+k*2.1))
        r = pt['r']; pts = []
        for i in range(24):
            a = i/24*6.283; px = math.sin(a)*r*0.62*sq; py = -math.cos(a)*r*(1 if math.cos(a)>0 else 0.8)
            pts.append(((x+px*math.cos(rot)-py*math.sin(rot))*SS, (yv+px*math.sin(rot)+py*math.cos(rot))*SS))
        dr.polygon(pts, fill=pt['c']+(215,))
    return im.resize((W,H), Image.LANCZOS)

# ---------- audio ----------
def make_audio(path):
    sr = 44100; n = int(sr*DUR); t_ = np.arange(n)/sr; out = np.zeros(n)
    chords = [[146.83,185,220,277.2],[130.8,164.8,196,246.9],[110,138.6,164.8,207.7],[123.5,155.6,185,233]]
    for i,ch in enumerate(chords):
        s0, s1 = i*3.5, i*3.5+4.6
        env = np.clip((t_-s0)/1.5,0,1)*np.clip((s1-t_)/1.5,0,1); env[(t_<s0)|(t_>s1)] = 0
        for f in ch: out += 0.05*np.sin(2*np.pi*f*t_)*env + 0.02*np.sin(2*np.pi*f*2*t_)*env
    notes = [587.3,740,880,1108,880,740,987.8,740,659.3,880,1108,1318.5,1108,880]
    for i,f in enumerate(notes):
        s0 = 2.0+i*0.62; m = t_>=s0; tt = np.where(m, t_-s0, 0)
        out += m*0.09*(np.sin(2*np.pi*f*tt)+0.4*np.sin(2*np.pi*f*2.01*tt))*np.exp(-tt*2.6)
    # chime at the seal burst
    m = t_>=1.9; tt = np.where(m, t_-1.9, 0)
    for f in (1760,2217,2637): out += m*0.07*np.sin(2*np.pi*f*tt)*np.exp(-tt*2.2)
    ir = np.random.RandomState(1).randn(int(sr*1.6))*np.exp(-np.arange(int(sr*1.6))/sr*3.0)*0.02
    from numpy.fft import rfft, irfft
    L = n+len(ir); wet = irfft(rfft(out, L)*rfft(ir, L), L)[:n]
    out = out*0.7+wet*0.9; out *= np.clip((DUR-t_)/1.2,0,1)*np.clip(t_/0.6,0,1)
    out = out/np.max(np.abs(out))*0.8
    import wave
    w = wave.open(path,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
make_audio('audio.wav')

# ---------- render ----------
ff = subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-i','audio.wav','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',A.out], stdin=subprocess.PIPE)
TXT0, STEP = 4.5, 0.62
YOU = text_layer('You are invited', CI(46), GOLD2, w=500)
for fi in range(N):
    tm = fi/FPS
    fr = BG.copy()
    paste(fr, fx_layer(tm), 0, 0)
    fin = ease(tm/1.0); fade_env = 1-eio((tm-3.0)/0.6); slide = eio((tm-2.9)/1.1)*260
    ea = fin*fade_env
    if ea > 0:
        sc = 0.9+0.1*fin
        def sz(im): return im.resize((int(im.width*sc), int(im.height*sc)), Image.LANCZOS) if sc < 0.999 else im
        ox = EX+EW*(1-sc)/2; oy = EY+EH*(1-sc)/2 + slide
        op = eio((tm-1.8)/1.0)
        flap = flap_img(op); fx_ = EX; fy_ = EY - FLAP_H + slide
        paste(fr, ENV_BACK, EX, EY+slide, ea)
    if ea > 0:
        if op > 0.5: paste(fr, flap, fx_, fy_, ea)
        paste(fr, ENV_FRONT, EX, EY+slide, ea)
        if op <= 0.5: paste(fr, flap, fx_, fy_, ea)
        # seal
        if tm < 2.0:
            pulse = 0.07*math.sin(tm*5) if tm > 1.0 else 0
            sl = seal_img(1.0, pulse); paste(fr, sl, W/2-150, EY+EH*0.30-150+slide, ea)
        elif tm < 2.5:
            k = (tm-2.0)/0.5; sl = seal_img(1+1.8*k, 0); paste(fr, sl, W/2-150, EY+EH*0.30-150+slide, ea*(1-k))
        paste(fr, YOU, W/2-250, EY+EH+70+slide, ea*(1-eio((tm-1.6)/0.5)))
    # card
    rise = eio((tm-2.9)/1.5)
    if rise > 0:
        s = 0.34+0.66*ease((tm-2.9)/1.5)
        cim = CARD.resize((int(CARD.width*s), int(CARD.height*s)), Image.LANCZOS) if s < 0.999 else CARD
        tx = CX0-40; ty = CY0-40
        cxm = W/2 - cim.width/2; cym = (EY+EH/2-cim.height/2)*(1-rise) + (CY0-40*s)*rise - (0 if s>=1 else 0)
        if s >= 0.999: cxm, cym = tx, ty
        paste(fr, cim, cxm, cym, min(1, (tm-2.9)/0.35))
    # texts
    if tm > TXT0-0.2:
        for idx, (layer, ly, kind) in enumerate(items):
            a = ease((tm-(TXT0+idx*STEP))/0.9)
            if a <= 0: continue
            off = int((1-a)*22)
            if kind == 'heart':
                sc2 = 1+0.08*math.sin(tm*5)
                hl = Image.new('RGBA', (120,100), (0,0,0,0)); ImageDraw.Draw(hl).polygon(heart_pts(60,50,1.6*sc2), fill=ROSE)
                paste(fr, hl, CX0+CW/2-60, CY0+ly-20+off, a)
            elif kind == 'gold':
                paste(fr, gold_text(layer, int(tm*90)), CX0+(CW-560)/2, CY0+ly+off, a)
            else:
                paste(fr, layer, CX0+(CW-layer.width)/2, CY0+ly+off, a)
    # end fade
    if tm > DUR-0.5:
        fr = Image.blend(fr, BG, min(1, (tm-(DUR-0.5))/0.5)*0.0)
    ff.stdin.write(fr.tobytes())
    if fi % 60 == 0: print('frame', fi, '/', N, flush=True)
ff.stdin.close(); ff.wait(); print('done', A.out)
