"""Jadwal 37 shot v9: set, aktor (pose/posisi per t 0..1), kamera.
Koordinat Blender: X kanan, Y kedalaman (+ menjauh kamera), Z atas.
Aktor pos = (x, y, z_lantai). Kamera = (pos, target, fov_vertikal).
"""
import math

FRAMES = [40, 81, 62, 128, 194, 170, 104, 98, 179, 113, 54, 128, 136, 70,
          125, 152, 70, 77, 116, 61, 37, 52, 36, 85, 130, 63, 97, 104, 81,
          70, 44, 73, 92, 63, 53, 98, 118]
STARTS = []
_s = 0
for _f in FRAMES:
    STARTS.append(_s); _s += _f
TOTAL = _s  # 3454


def L(a, b, t):
    return a + (b - a) * t


def E(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def seg(t, a, b):
    return E((t - a) / (b - a)) if b > a else (1.0 if t >= b else 0.0)


def V(a, b, t):
    return tuple(L(a[i], b[i], E(t)) for i in range(3))


def cam(p0, p1, t0, t1, f0, f1):
    return lambda t: (V(p0, p1, t), V(t0, t1, t), L(f0, f1, E(t)))


def actor(kind, h, pos, pose, flip=False):
    return dict(kind=kind, h=h, pos=pos, pose=pose, flip=flip)


def P(pose, expr="netral", cyc=0.0):
    return lambda t: (pose, (t * cyc) % 1.0, expr)


SHOTS = {}

# S01 virus melayang void
SHOTS[1] = dict(set="void", actors=[], cam=cam((0.7, -2.2, 1.5), (0.2, -1.4, 1.35),
                                               (0, 0, 1.3), (0, 0, 1.3), 34, 28))
# S02 organ aman, siluet darto + virus melintas (virus di scene)
SHOTS[2] = dict(set="organs", actors=[
    actor("darto", 2.5, lambda t: (0, 0.6, 0), P("stand", "netral"))],
    cam=cam((-1.4, -3.4, 1.5), (1.2, -3.2, 1.6), (0, 0.4, 1.3), (0, 0.4, 1.3), 38, 34))
# S03 otak dibajak
SHOTS[3] = dict(set="brain", actors=[],
                cam=cam((1.9, -2.6, 2.0), (0.6, -1.7, 1.5), (0, 0, 1.25),
                        (0, 0, 1.1), 36, 30))
# S04 gelas foreground, darto takut
SHOTS[4] = dict(set="home", actors=[
    actor("darto", 1.72, lambda t: (0.15, 0.9, 0),
          lambda t: ("wipe", 0, "netral") if t < 0.35 else
          (("fear", 0, "fear") if t < 0.75 else ("sit", 0, "fear")))],
    cam=cam((0.85, -2.3, 1.35), (0.55, -1.8, 1.4), (0, 0.5, 1.05),
            (0.1, 0.7, 1.15), 34, 30))
# S05 petromak meredup, darto usap betis
SHOTS[5] = dict(set="home", actors=[
    actor("darto", 1.72, lambda t: (0.1, 0.9, 0),
          lambda t: ("rub", t * 3, "gelisah") if t < 0.45 else ("sit", 0, "gelisah"))],
    cam=cam((0.2, -3.2, 1.0), (0.05, -1.5, 1.25), (0, 0.6, 0.95),
            (0.1, 0.8, 1.1), 38, 30))
# S06 buku medis + stempel
SHOTS[6] = dict(set="book", actors=[],
                cam=cam((0, -1.5, 2.3), (0.7, -2.3, 2.7), (0, 0.2, 0.75),
                        (0, 0.3, 0.9), 36, 40))
# S07 lorong, darto jalan bawa kayu, anjing gigit (anjing 3D di scene)
SHOTS[7] = dict(set="alley", actors=[
    actor("darto", 1.72, lambda t: (L(1.5, -0.7, seg(t, 0, 0.62)) if t < 0.62
                                    else L(-0.7, -1.9, seg(t, 0.78, 1)), 0.4, 0),
          lambda t: ("carry", t * 2.6, "netral") if t < 0.6 else
          (("stand", 0, "shock") if t < 0.78 else ("carry", t * 2.6, "netral")))],
    cam=cam((1.5, -3.6, 0.85), (-0.9, -3.4, 0.95), (0.8, 0.3, 0.8),
            (-1.1, 0.3, 0.85), 44, 42))
# S08 makro betis + kalender
SHOTS[8] = dict(set="calf", actors=[
    actor("darto", 2.6, lambda t: (0.15, 0.7, -0.12), P("stand", "netral"))],
    cam=cam((0.35, -1.5, 0.42), (0.3, -1.3, 0.4), (-0.1, 0.5, 0.3),
            (-0.1, 0.5, 0.3), 30, 28))
# S09 selam bawah kulit
SHOTS[9] = dict(set="skin", actors=[],
                cam=cam((0, -2.4, 1.9), (0.55, -1.6, 0.9), (0, 0.2, 1.0),
                        (0, 0.2, 0.85), 38, 34))
# S10 pembuluh + ronda imun
SHOTS[10] = dict(set="vessel", actors=[],
                 cam=cam((0, -3.0, 2.2), (0.75, -1.9, 1.2), (0, 0.2, 1.0),
                         (0.25, 0.2, 0.95), 40, 34))
# S11 masuk ujung saraf
SHOTS[11] = dict(set="nerve_in", actors=[],
                 cam=cam((0, -2.2, 1.3), (0, -0.9, 1.25), (0, 0.6, 1.25),
                         (0, 1.2, 1.25), 38, 46))
# S12 peta tubuh 2cm/hari
SHOTS[12] = dict(set="map", actors=[
    actor("darto", 2.3, lambda t: (0, 0.7, 0), P("stand", "netral"))],
    cam=cam((0, -3.4, 0.75), (0, -2.7, 1.95), (0, 0.5, 0.75),
            (0, 0.5, 1.9), 38, 34))
# S13 lorong 3 bulan lewat
def _s13pos(t):
    k = min(2, int(t * 3)); u = (t * 3) % 1
    return (L(2.1, -2.1, u), 0.4, 0)
SHOTS[13] = dict(set="alley", actors=[
    actor("darto", 1.72, _s13pos, lambda t: ("walk", t * 7.5, "ceria"))],
    cam=cam((-1.0, -4.3, 1.5), (-0.9, -4.2, 1.5), (0.2, 0.3, 0.95),
            (0.2, 0.3, 0.95), 40, 40))
# S14 tidur, jam kain
SHOTS[14] = dict(set="home_bed", actors=[
    actor("darto", 1.72, lambda t: (-0.1, 1.0, 0.42), P("sleep", "sleep"))],
    cam=cam((0, -3.3, 0.95), (0, -1.6, 1.2), (0, 0.7, 0.85),
            (-0.05, 0.9, 0.95), 38, 30))
# S15 tumbukan batang otak
SHOTS[15] = dict(set="brain", actors=[],
                 cam=cam((1.7, -2.5, 1.5), (0.45, -1.25, 1.0), (0, 0, 1.1),
                         (0, 0, 0.85), 36, 28))
# S16 flu, termometer, mondar-mandir
SHOTS[16] = dict(set="home", actors=[
    actor("darto", 1.72,
          lambda t: (0.1, 0.9, 0) if t < 0.62 else
          (L(0.1, -0.8, seg(t, 0.62, 0.82)) if t < 0.82
           else L(-0.8, 0.2, seg(t, 0.82, 1)), 0.7, 0),
          lambda t: ("sit_hold", 0, "lelah") if t < 0.62 else ("walk", t * 4, "lelah"))],
    cam=cam((-2.1, -2.6, 1.45), (-1.3, -2.4, 1.5), (0, 0.7, 1.05),
            (-0.2, 0.6, 1.05), 36, 32))
# S17 kesemutan betis
SHOTS[17] = dict(set="calf", actors=[
    actor("darto", 2.6, lambda t: (0.15, 0.7, -0.12),
          lambda t: ("rub", t * 5, "wince"))],
    cam=cam((0.6, -1.55, 0.45), (0.42, -1.35, 0.42), (-0.08, 0.5, 0.3),
            (-0.08, 0.5, 0.3), 30, 28))
# S18 berbaring menunggu, cahaya bergerak
SHOTS[18] = dict(set="home_bed", actors=[
    actor("darto", 1.72, lambda t: (-0.1, 1.0, 0.42), P("sleep", "pasrah"))],
    cam=cam((0, -3.4, 1.5), (0, -3.1, 1.5), (0, 0.7, 0.9),
            (0, 0.7, 0.9), 36, 34))
# S19 bayangan peluru raksasa di dinding
SHOTS[19] = dict(set="home_bed", actors=[
    actor("darto", 1.72, lambda t: (-0.35, 1.0, 0.42), P("sleep", "sleep"))],
    cam=cam((2.6, -2.4, 1.5), (2.1, -2.0, 1.5), (0, 0.9, 1.1),
            (0, 0.9, 1.1), 38, 36))
# S20 pos kesehatan hujan malam
SHOTS[20] = dict(set="pos_ext", actors=[
    actor("rani", 1.66, lambda t: (0.55, 1.55, 0.55),
          lambda t: ("write", t * 6, "serius"))],
    cam=cam((-1.1, -4.6, 0.8), (0, -3.2, 1.45), (0, 1.0, 1.5),
            (0.2, 1.2, 1.55), 40, 36))
# S21 ACT-CUP sudut 1
SHOTS[21] = dict(set="pos", actors=[
    actor("darto", 1.72, lambda t: (-0.35, 0.68, 0.02),
          lambda t: ("sit", 0, "lelah") if t < 0.45 else ("sit_hold", 0, "gelisah")),
    actor("rani", 1.66, lambda t: (0.85, 1.15, 0), P("stand_hold", "peduli"))],
    cam=cam((2.2, -2.1, 1.5), (1.9, -1.8, 1.42), (-0.1, 0.8, 1.1),
            (-0.15, 0.8, 1.15), 38, 34))
# S22 ACT-CUP sudut 2 CU
SHOTS[22] = dict(set="pos", actors=[
    actor("darto", 1.72, lambda t: (-0.35, 0.68, 0.02),
          lambda t: ("sit_drink", 0, "fear") if t < 0.55 else ("fear", 0, "fear"))],
    cam=cam((0.45, -1.15, 1.5), (0.38, -1.05, 1.48), (-0.3, 0.85, 1.35),
            (-0.32, 0.85, 1.32), 30, 28))
# S23 angin jendela
SHOTS[23] = dict(set="pos", actors=[
    actor("darto", 1.72, lambda t: (0.55, 1.2, 0.18), P("sit", "fear"))],
    cam=cam((-2.0, -2.7, 1.55), (-1.5, -2.3, 1.5), (0.35, 1.0, 1.3),
            (0.3, 1.0, 1.3), 38, 36))
# S24 gelas bergulir lantai, tangan terkulai
SHOTS[24] = dict(set="pos_floor", actors=[
    actor("darto", 1.72, lambda t: (0.35, 1.35, 0.42), P("sleep", "pasrah"))],
    cam=cam((0, -1.7, 0.42), (0, -1.35, 0.4), (0, 0.5, 0.3),
            (0, 0.5, 0.3), 32, 30))
# S25 diorama desa jendela padam
SHOTS[25] = dict(set="village", actors=[],
                 cam=cam((0, -3.4, 1.3), (0, -5.2, 4.6), (0, 1.2, 1.0),
                         (0, 1.6, 0.4), 40, 38))
# S26 cincin 9 menit
SHOTS[26] = dict(set="village", actors=[],
                 cam=cam((0, -5.0, 1.6), (0, -2.6, 1.5), (0, 1.2, 1.2),
                         (0, 1.0, 1.25), 38, 32))
# S27 REWIND lorong sama, dito digigit
SHOTS[27] = dict(set="alley", actors=[
    actor("dito", 1.42, lambda t: (L(1.5, -0.55, seg(t, 0.16, 0.62)) if t < 0.62
                                   else -0.55, 0.4, 0),
          lambda t: ("walk", t * 3.2, "ceria") if t < 0.62 else
          (("stand", 0, "shock") if t < 0.8 else ("rub", t * 3, "wince")))],
    cam=cam((1.5, -3.6, 0.85), (-0.7, -3.4, 0.95), (0.8, 0.3, 0.8),
            (-0.8, 0.3, 0.85), 44, 42))
# S28 dito lari ke pos
SHOTS[28] = dict(set="alley", actors=[
    actor("dito", 1.42, lambda t: (L(0.9, -2.3, seg(t, 0.14, 1)), 0.35, 0),
          lambda t: ("crouch", 0, "berani") if t < 0.14 else ("run", t * 5.5, "berani")),
    actor("rani", 1.66, lambda t: (-2.55, 0.9, 0), P("wave", "peduli", cyc=3))],
    cam=cam((2.1, -3.3, 0.8), (0.4, -3.6, 0.95), (0.5, 0.3, 0.8),
            (-1.4, 0.4, 0.9), 42, 44))
# S29 area cuci, rani buka keran
SHOTS[29] = dict(set="wash", actors=[
    actor("dito", 1.42, lambda t: (-0.45, 0.75, 0.1), P("legup", "wince")),
    actor("rani", 1.66, lambda t: (0.55, 0.7, 0),
          lambda t: ("stand", 0, "serius") if t < 0.3 else
          (("crouch", 0, "serius") if t < 0.72 else ("point", 0, "serius")))],
    cam=cam((0.6, -2.9, 1.05), (0.15, -2.2, 0.9), (0, 0.6, 0.8),
            (0.05, 0.6, 0.75), 36, 32))
# S30 makro cuci sabun betis
SHOTS[30] = dict(set="wash_macro", actors=[
    actor("dito", 2.3, lambda t: (-0.35, 0.55, -0.55),
          lambda t: ("wash", t * 4, "serius"))],
    cam=cam((0.55, -2.0, 1.15), (0.35, -1.7, 1.05), (-0.15, 0.6, 0.62),
            (-0.15, 0.6, 0.62), 32, 30))
# S31 timer 15 menit
SHOTS[31] = dict(set="wash", actors=[
    actor("dito", 1.42, lambda t: (-0.5, 0.75, 0.1),
          lambda t: ("legup", math.sin(t * 20) * 0.02, "netral")),
    actor("rani", 1.66, lambda t: (0.75, 0.85, 0),
          lambda t: ("point", 0, "serius") if t < 0.25 else ("sit_hold", 0, "peduli"))],
    cam=cam((2.3, -3.1, 1.45), (2.3, -3.1, 1.45), (0, 0.6, 0.95),
            (0, 0.6, 0.95), 40, 40))
# S32 molekul sabun hancurkan virus
SHOTS[32] = dict(set="micro", actors=[],
                 cam=cam((1.15, -1.9, 1.6), (-0.65, -1.55, 1.35), (0, 0.2, 1.15),
                         (0, 0.2, 1.15), 34, 30))
# S33 kulkas vaksin
SHOTS[33] = dict(set="vaccine", actors=[
    actor("rani", 1.66, lambda t: (0.25, 0.85, 0),
          lambda t: ("stand_hold", 0, "serius")),
    actor("dito", 1.42, lambda t: (-0.95, -0.15, 0.12),
          lambda t: ("sit", math.sin(t * 14) * 0.03, "ceria"))],
    cam=cam((-1.9, -2.7, 1.1), (0.3, -2.3, 1.35), (-0.25, 0.7, 1.0),
            (0.25, 0.8, 1.08), 38, 34))
# S34 suntik vaksin
SHOTS[34] = dict(set="vaccine", actors=[
    actor("rani", 1.66, lambda t: (0.62, 0.75, 0), P("inject", "serius")),
    actor("dito", 1.42, lambda t: (-0.35, 0.8, 0.12),
          lambda t: ("armout", 0, "wince") if t < 0.75 else ("sit", 0, "lega"))],
    cam=cam((1.05, -2.2, 1.5), (0.85, -1.75, 1.4), (0.05, 0.7, 1.1),
            (0.0, 0.7, 1.1), 34, 30))
# S35 antibodi tahan virus di peta
SHOTS[35] = dict(set="map", actors=[
    actor("dito", 2.05, lambda t: (0, 0.7, 0), P("stand", "ceria"))],
    cam=cam((0, -3.3, 0.8), (0, -2.7, 1.95), (0, 0.5, 0.8),
            (0, 0.5, 1.9), 38, 34))
# S36 teras pagi minum tenang (ulang sudut S04)
SHOTS[36] = dict(set="terrace", actors=[
    actor("dito", 1.42, lambda t: (0.15, 0.9, 0),
          lambda t: ("sit", 0, "ceria") if t < 0.3 else
          (("sit_hold", 0, "ceria") if t < 0.55 else
           (("sit_drink", 0, "lega") if t < 0.85 else ("sit", 0, "lega"))))],
    cam=cam((0.85, -2.3, 1.3), (0.55, -1.8, 1.35), (0, 0.5, 1.0),
            (0.1, 0.7, 1.1), 34, 30))
# S37 lari fajar + end card
SHOTS[37] = dict(set="alley_dawn", actors=[
    actor("dito", 1.42, lambda t: (0.35, 0.55, 0) if t < 0.22 else
          (L(0.35, -3.4, seg(t, 0.22, 0.78)), L(0.55, -0.5, seg(t, 0.22, 0.78)), 0),
          lambda t: ("sit_hold", 0, "ceria") if t < 0.14 else
          (("crouch", 0, "berani") if t < 0.22 else ("run", t * 6, "ceria")))],
    cam=cam((0.7, -2.5, 0.6), (-1.3, -2.2, 0.8), (0.2, 0.5, 0.72),
            (-2.05, 0.1, 0.85), 42, 40))
