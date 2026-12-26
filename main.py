#!/usr/bin/env python3
"""Hamster vs Croissant: a wordless rescue - procedural, stdlib only."""
import math, os, random, struct, zlib

S = 1024
buf = bytearray(S * S * 3)
rng = random.Random(20261226)

def cc(v): return 0 if v < 0 else 255 if v > 255 else int(v)
def blend(a, b, t): return tuple(a[i] + (b[i]-a[i])*t for i in range(3))

def span(y, x0, x1, col, alpha=1.0):
    x0, x1 = max(0, int(x0)), min(S, int(x1))
    if x1 <= x0 or not (0 <= y < S): return
    i = (y*S + x0) * 3
    if alpha >= 1:
        buf[i:i+(x1-x0)*3] = bytes((cc(col[0]), cc(col[1]), cc(col[2]))) * (x1-x0)
    else:
        ia = 1-alpha
        cr, cg, cb = col[0]*alpha, col[1]*alpha, col[2]*alpha
        for j in range(i, i+(x1-x0)*3, 3):
            buf[j]   = int(buf[j]*ia + cr)
            buf[j+1] = int(buf[j+1]*ia + cg)
            buf[j+2] = int(buf[j+2]*ia + cb)

def dot(x, y, col, alpha=1.0):
    if 0 <= x < S and 0 <= y < S:
        span(y, x, x+1, col, alpha)

def box(x0, y0, x1, y1, col, alpha=1.0):
    for y in range(max(0,int(y0)), min(S,int(y1))):
        span(y, x0, x1, col, alpha)

def oval(cx, cy, rx, ry, col, alpha=1.0, rot=0.0):
    if rot == 0.0:
        for y in range(max(0,int(cy-ry)), min(S,int(cy+ry)+1)):
            t = (y-cy)/ry
            if abs(t) < 1:
                dx = rx*math.sqrt(1-t*t)
                span(y, cx-dx, cx+dx, col, alpha)
        return
    r = max(rx, ry)+2
    cs, sn = math.cos(rot), math.sin(rot)
    for y in range(max(0,int(cy-r)), min(S,int(cy+r)+1)):
        for x in range(max(0,int(cx-r)), min(S,int(cx+r)+1)):
            dx, dy = x-cx, y-cy
            u = (dx*cs+dy*sn)/rx; v = (-dx*sn+dy*cs)/ry
            if u*u+v*v <= 1: dot(x, y, col, alpha)

def disc(cx, cy, r, col, alpha=1.0): oval(cx, cy, r, r, col, alpha)

def seg(x0, y0, x1, y1, r, col, alpha=1.0):
    n = max(2, int(math.hypot(x1-x0, y1-y0)/max(2.0, r*0.45)))
    for k in range(n+1):
        t = k/n
        disc(x0+(x1-x0)*t, y0+(y1-y0)*t, r, col, alpha)

def curve(p0, p1, p2, p3, r0, r1, col, alpha=1.0):
    pts = []
    for i in range(41):
        t = i/40; s = 1-t
        pts.append((s**3*p0[0]+3*s*s*t*p1[0]+3*s*t*t*p2[0]+t**3*p3[0],
                    s**3*p0[1]+3*s*s*t*p1[1]+3*s*t*t*p2[1]+t**3*p3[1]))
    total = sum(math.hypot(pts[i+1][0]-pts[i][0], pts[i+1][1]-pts[i][1]) for i in range(40)) or 1
    done = 0.0
    for i in range(40):
        x0, y0 = pts[i]; x1, y1 = pts[i+1]
        ln = math.hypot(x1-x0, y1-y0)
        n = max(1, int(ln/max(2.5, min(r0,r1)*0.42)))
        for k in range(n):
            t = k/n; g = (done+ln*t)/total
            disc(x0+(x1-x0)*t, y0+(y1-y0)*t, r0+(r1-r0)*g, col, alpha)
        done += ln
    disc(pts[-1][0], pts[-1][1], r1, col, alpha)

def shape(pts, col, alpha=1.0):
    ys = [p[1] for p in pts]
    for y in range(max(0,int(min(ys))), min(S,int(max(ys))+1)):
        nodes = []
        for i in range(len(pts)):
            x0, y0 = pts[i]; x1, y1 = pts[(i+1) % len(pts)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y-y0)/(y1-y0)*(x1-x0))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            span(y, nodes[i], nodes[i+1], col, alpha)

# ---------------- palette ----------------
INK    = (74, 48, 36)
FUR    = (238, 166, 96)
FUR_D  = (206, 128, 66)
CREAM  = (255, 240, 216)
CRUST  = (222, 146, 58)
CRUST_D= (178, 102, 38)
CRUST_L= (250, 196, 104)
WOOD   = (170, 112, 66)
WOOD_D = (128, 80, 46)

# wall: warm vertical gradient + soft sun glow
for y in range(S):
    col = blend((252, 226, 188), (238, 192, 146), y/(S-1))
    span(y, 0, S, col)
disc(250, 240, 380, (255, 244, 200), 0.35)
disc(250, 240, 250, (255, 248, 214), 0.35)
# wallpaper dots
for gy in range(60, 660, 92):
    for gx in range(46 + (gy//92 % 2)*46, 1024, 92):
        disc(gx, gy, 5, (232, 184, 138), 0.55)

# window, top-left, morning light
box(64, 64, 356, 392, (146, 96, 60))
box(84, 84, 336, 372, (176, 224, 238))
disc(150, 150, 44, (255, 226, 120))
for r in (58, 74):
    for k in range(12):
        a = k*math.pi/6
        seg(150+math.cos(a)*(r-8), 150+math.sin(a)*(r-8),
            150+math.cos(a)*(r+6), 150+math.sin(a)*(r+6), 4, (255, 214, 100), 0.9)
oval(258, 150, 58, 26, (255, 255, 255), 0.95)
oval(300, 168, 44, 20, (255, 255, 255), 0.95)
shape([(84,372),(170,268),(238,332),(300,272),(336,318),(336,372)], (140, 196, 150))
box(202, 84, 218, 372, (146, 96, 60)); box(84, 218, 336, 234, (146, 96, 60))
box(52, 392, 368, 414, (170, 112, 66))
# plant on the sill
shape([(268,392),(330,392),(318,344),(280,344)], (206, 102, 72))
for dx, dy, rot in [(-26,-44,-0.7),(0,-58,0.0),(26,-44,0.7),(-14,-30,-0.35),(14,-30,0.35)]:
    oval(299+dx, 344+dy, 13, 30, (86, 168, 96), 1, rot)

# bunting across the top right (plain flags, no letters)
curve((400,52),(620,120),(820,110),(1004,40), 3.5, 3.5, INK, 0.75)
flag_cols = [(238,110,92),(250,196,90),(110,190,170),(238,150,180),(140,180,230)]
for i in range(9):
    t = 0.06 + i*0.11
    x = 400 + 604*t
    y = 52 + 74*math.sin(t*math.pi) - 10*t
    shape([(x-30,y),(x+30,y),(x,y+58)], flag_cols[i % 5])

# shelf with jars, top-right
box(636, 252, 992, 268, WOOD_D)
for jx, body, lid in [(676,(238,120,110),(180,70,60)), (756,(250,196,90),(200,140,50)),
                      (836,(150,210,190),(90,150,130)), (916,(240,170,200),(190,110,150))]:
    box(jx-30, 176, jx+30, 252, body)
    oval(jx, 252, 30, 8, body); box(jx-34, 162, jx+34, 180, lid)
    box(jx-20, 192, jx-8, 238, (255,255,255), 0.35)
    disc(jx+8, 222, 9, (255,255,255), 0.5)

# ---------------- counter ----------------
box(0, 688, 1024, 1024, WOOD)
box(0, 688, 1024, 726, (196, 138, 86))
box(0, 726, 1024, 734, WOOD_D)
for x in range(90, 1024, 168):
    box(x, 734, x+5, 1024, WOOD_D, 0.65)
oval(512, 706, 500, 30, (255, 224, 160), 0.28)
# checkered cloth under the croissant's plate
for r_i in range(3):
    for c_i in range(9):
        if (r_i+c_i) % 2 == 0:
            box(470+c_i*56, 726+r_i*30, 470+(c_i+1)*56, 726+(r_i+1)*30, (238, 120, 100), 0.5)
        else:
            box(470+c_i*56, 726+r_i*30, 470+(c_i+1)*56, 726+(r_i+1)*30, (255, 246, 228), 0.55)

# giant plate, partly escaped from
oval(742, 724, 268, 40, (90, 54, 34), 0.30)
oval(742, 712, 268, 42, (250, 248, 240))
oval(742, 710, 222, 32, (238, 240, 244))
oval(742, 710, 222, 32, (250, 248, 240), 0.0)

# ---------------- the giant croissant ----------------
# crescent spine from lower-left tip up and over to the right tip
spine = []
for i in range(61):
    t = i/60
    ang = math.radians(205 - 235*t)          # sweep of the crescent
    cx = 718 + 208*math.cos(ang)
    cy = 432 + 156*math.sin(ang)
    spine.append((cx, cy, t))
def seg_radius(t):
    return 25 + 94*math.sin(math.pi*min(1, max(0, t)))**0.8
# soft shadow on counter
oval(726, 730, 300, 34, (90, 54, 34), 0.28)
# body: overlapping baked segments, dark rim first
for cx, cy, t in spine[::2]:
    disc(cx, cy+7, seg_radius(t)+6, CRUST_D)
for cx, cy, t in spine[::2]:
    disc(cx, cy, seg_radius(t), CRUST)
# segment grooves + golden tops, drawn as fat arcs across the spine
for k in range(1, 8):
    t = k/8
    i = int(t*60)
    cx, cy, _ = spine[i]
    px_, py_, _ = spine[max(0, i-3)]; nx_, ny_, _ = spine[min(60, i+3)]
    dx, dy = nx_-px_, ny_-py_
    ln = math.hypot(dx, dy) or 1
    ux, uy = -dy/ln, dx/ln                     # across the croissant
    r = seg_radius(t)
    curve((cx-ux*r*0.92, cy-uy*r*0.92), (cx-ux*r*0.3-dx/ln*16, cy-uy*r*0.3-dy/ln*16),
          (cx+ux*r*0.3-dx/ln*16, cy+uy*r*0.3-dy/ln*16), (cx+ux*r*0.92, cy+uy*r*0.92),
          7, 7, CRUST_D, 0.65)
    curve((cx-ux*r*0.7-dx/ln*20, cy-uy*r*0.7-dy/ln*20), (cx-dx/ln*30, cy-dy/ln*30),
          (cx+ux*r*0.4-dx/ln*24, cy+uy*r*0.4-dy/ln*24), (cx+ux*r*0.72-dx/ln*14, cy+uy*r*0.72-dy/ln*14),
          10, 10, CRUST_L, 0.55)
# flaky speckles + shine, deterministic
for _ in range(150):
    t = rng.random(); i = int(t*60)
    cx, cy, _ = spine[i]
    a = rng.uniform(0, 6.283); rr = seg_radius(t)*math.sqrt(rng.random())*0.88
    disc(cx+math.cos(a)*rr, cy+math.sin(a)*rr, rng.uniform(2.5, 6),
         CRUST_L if rng.random() < 0.6 else CRUST_D, 0.75)
for cx, cy, t in spine[18:44:6]:
    oval(cx-18, cy-seg_radius(t)*0.55, 34, 11, (255, 232, 170), 0.32, -0.5)
# crumb trail behind (it has been dragged this far)
for cx, cy, r in [(952,716,13),(906,736,10),(986,742,9),(862,752,8),(1006,706,7),(820,766,6)]:
    disc(cx, cy, r, CRUST); disc(cx-r*0.3, cy-r*0.3, r*0.45, CRUST_L)

# rope tied around the near tip, running to the hamster's paws
tip = spine[2]
for off in (-16, 0, 16):
    curve((tip[0]+off, tip[1]-34), (tip[0]+off-26, tip[1]+6),
          (tip[0]+off-8, tip[1]+40), (tip[0]+off+22, tip[1]+52), 7, 7, (150, 104, 62))
seg(tip[0]-24, tip[1]+26, 372, 596, 7, (150, 104, 62))
seg(tip[0]-24, tip[1]+40, 372, 624, 7, (132, 90, 54))
for k in range(9):  # rope twist ticks
    t = k/8
    x = (tip[0]-24)*(1-t) + 372*t; y = (tip[1]+33)*(1-t) + 610*t
    seg(x-6, y-9, x+6, y+9, 3, (196, 150, 96))

# ---------------- the tiny determined hamster ----------------
hx, hy = 252, 566                      # leaning back, hauling leftward
oval(hx+8, 726, 118, 20, (90, 54, 34), 0.32)
# skid marks + effort lines behind the feet
for sy in (706, 724):
    seg(96, sy, 196, sy+4, 5, WOOD_D, 0.55)
for lx, ly in [(70,560),(52,612),(78,664)]:
    seg(lx, ly, lx+62, ly+8, 6, (214, 150, 100), 0.8)
# tail puff
disc(hx-96, hy+74, 30, CREAM); disc(hx-104, hy+62, 20, (255, 250, 240))
# braced feet
oval(hx-62, 712, 44, 17, FUR_D, 1, 0.25)
oval(hx+52, 716, 46, 17, FUR_D, 1, -0.15)
for fx in (hx-88, hx+72):
    for k in range(3):
        seg(fx+k*12, 704, fx+k*12, 716, 3, INK, 0.4)
# round body tilted back
oval(hx, hy+30, 104, 112, INK)
oval(hx, hy+24, 97, 106, FUR)
oval(hx+16, hy+62, 62, 68, CREAM)                    # belly
oval(hx-38, hy-30, 52, 66, FUR_D, 0.55, 0.4)         # back shading patch
# ears
for ex, ey in [(hx-52, hy-84), (hx+38, hy-100)]:
    disc(ex, ey, 34, FUR_D); disc(ex, ey, 20, (250, 190, 170)); disc(ex, ey, 10, (238, 150, 150))
# head merged with body: muzzle toward the rope (right)
oval(hx+52, hy-44, 62, 50, FUR)
oval(hx+78, hy-26, 44, 34, CREAM)                    # puffed cheek
oval(hx+30, hy-14, 36, 28, CREAM)
disc(hx+116, hy-40, 10, (226, 110, 110))             # nose
curve((hx+104,hy-24),(hx+92,hy-12),(hx+76,hy-12),(hx+66,hy-20), 4, 4, INK)
# two buck teeth under the muzzle
box(hx+84, hy-16, hx+102, hy+4, (255, 255, 255))
box(hx+92, hy-16, hx+94, hy+4, INK, 0.55)
# determined eye + brow, squeezed shut with effort on the far side
disc(hx+44, hy-66, 13, INK); disc(hx+48, hy-71, 4.5, (255,255,255))
curve((hx+24,hy-94),(hx+42,hy-88),(hx+56,hy-87),(hx+68,hy-92), 5, 4, INK)
curve((hx-16,hy-70),(hx-4,hy-62),(hx+6,hy-62),(hx+14,hy-70), 5, 5, INK)
oval(hx+6, hy-34, 22, 13, (250, 160, 140), 0.8)      # blush
# whiskers straining forward
for wy, tilt in [(-52,-14),(-40,0),(-28,14)]:
    seg(hx+104, hy+wy, hx+164, hy+wy+tilt, 3, (255, 252, 244), 0.95)
# arms stretched to the rope, paws gripping
curve((hx+66,hy+18),(hx+104,hy+2),(hx+118,hy-4),(372,596), 19, 15, FUR)
curve((hx+60,hy+52),(hx+102,hy+40),(hx+118,hy+32),(372,624), 19, 15, FUR_D)
disc(384, 586, 18, (250, 214, 170)); disc(362, 626, 18, (250, 214, 170))
for k in range(2):
    seg(378+k*11, 576, 376+k*11, 590, 3, INK, 0.35)
    seg(356+k*11, 616, 354+k*11, 630, 3, INK, 0.35)
# sweat drops flying off
for sx, sy, r in [(hx-96,hy-92,13),(hx-126,hy-40,10),(hx-70,hy-140,9),(hx+96,hy-118,9)]:
    oval(sx, sy, r*0.72, r, (140, 210, 240), 0.95)
    disc(sx-r*0.25, sy-r*0.35, r*0.28, (255,255,255), 0.9)

# ---------------- cozy props ----------------
# mug of cocoa, left, steam curling
oval(112, 724, 58, 13, (90,54,34), 0.3)
shape([(66,640),(158,640),(148,720),(76,720)], (96, 168, 190))
oval(112, 640, 46, 13, (250, 248, 240)); oval(112, 640, 38, 10, (120, 74, 48))
curve((158,656),(196,660),(196,700),(152,704), 9, 9, (96, 168, 190))
disc(112, 682, 15, (250, 248, 240), 0.9)
for sx, ph in [(96, 0.5), (128, 2.4)]:
    pts = [(sx + math.sin(ph+t*5.0)*13, 622 - t*92) for t in [i/22 for i in range(23)]]
    for i in range(22):
        seg(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], 5.5-2.5*i/22, (255,252,246), 0.5)
# jam jar + butter dish near the plate
box(430, 640, 486, 716, (214, 74, 84)); oval(458, 716, 28, 8, (214,74,84))
box(426, 624, 490, 644, (250, 220, 150))
box(440, 656, 452, 700, (255,255,255), 0.4)
oval(560, 722, 62, 13, (90,54,34), 0.28)
oval(560, 714, 62, 15, (250,248,240))
shape([(524,714),(596,714),(584,678),(536,678)], (252, 224, 130))
oval(560, 678, 24, 8, (255, 240, 170))
# scattered crumbs near hamster's feet
for cx, cy, r in [(404,724,8),(436,742,6),(372,748,5),(150,756,6),(196,770,5)]:
    disc(cx, cy, r, CRUST); disc(cx-2, cy-2, r*0.45, CRUST_L)
# hearts of effort / love for the prize
def heart(cx, cy, s, col):
    disc(cx-s*0.42, cy-s*0.25, s*0.5, col)
    disc(cx+s*0.42, cy-s*0.25, s*0.5, col)
    shape([(cx-s*0.88,cy-s*0.05),(cx+s*0.88,cy-s*0.05),(cx,cy+s)], col)
heart(452, 452, 26, (238, 110, 130))
heart(512, 392, 17, (244, 150, 170))
heart(150, 470, 18, (244, 150, 170))
# sparkles
for sx, sy, r in [(486,300,9),(600,214,7),(96,452,7),(968,360,8)]:
    shape([(sx,sy-r*2),(sx+r*0.45,sy-r*0.45),(sx+r*2,sy),(sx+r*0.45,sy+r*0.45),
           (sx,sy+r*2),(sx-r*0.45,sy+r*0.45),(sx-r*2,sy),(sx-r*0.45,sy-r*0.45)],
          (250, 206, 110), 0.95)

# gentle vignette
for i in range(80):
    a = 0.13*(1-i/80)
    box(0, i, S, i+1, (96, 56, 36), a*0.45)
    box(0, S-1-i, S, S-i, (96, 56, 36), a)

def write_png(path):
    raw = b''.join(b'\x00' + bytes(buf[y*S*3:(y+1)*S*3]) for y in range(S))
    def chunk(tag, data):
        return (struct.pack('>I', len(data)) + tag + data
                + struct.pack('>I', zlib.crc32(tag+data) & 0xffffffff))
    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', S, S, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw, 9))
           + chunk(b'IEND', b''))
    folder = os.path.dirname(path)
    if folder: os.makedirs(folder, exist_ok=True)
    with open(path, 'wb') as f: f.write(png)

if __name__ == '__main__':
    try:
        write_png('/output/entry.png')
    except OSError:
        write_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'entry.png'))
