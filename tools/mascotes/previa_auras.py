#!/usr/bin/env python3
"""Previa offline das auras dos mascotes (porte fiel de AuraModel.kt / AuraParticles.kt / AuraLayer.kt).

Reimplementa em Python (numpy + Pillow) a simulacao de particulas (mesmas formulas, parametros, limite de 60
particulas, ate o gerador pseudo-aleatorio XorWow do kotlin.random.Random) e o desenho do Canvas do Compose
(blend aditivo / BlendMode.Plus so no tema escuro, SrcOver no claro).

Pre-requisito: PNGs transparentes dos mascotes em MASC_DIR, gerados por tools/mascotes/previa_mascote_png.py
(mesmo enquadramento do MascotStage, entao a aura cai exatamente atras do mascote como no app).

Uso:  python3 previa_auras.py [SAIDA_DIR]      (padrao /tmp/auras)
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

TAU = 2.0 * math.pi
AURA_MAX_PARTICLES = 60
AURA_FEET_Y = -0.68
AURA_HEAD_Y = 0.68
AURA_MAX_BOLTS = 3
AURA_BOLT_POINTS = 8
RAINBOW_PERIOD_S = 6.0

# ------------------------------------------------------------------------------------------ MascotStage
FOCAL_MM, CAMERA_DISTANCE, ELEVATION_DEG = 28.0, 2.0, 10.0
TARGET_Y, GROUND_Y, MODEL_SIZE, SENSOR_HEIGHT_MM = 0.08, -0.45, 1.0, 24.0
VISIBLE_HEIGHT = CAMERA_DISTANCE * SENSOR_HEIGHT_MM / FOCAL_MM


def ground_screen_fraction():
    cy = CAMERA_DISTANCE * math.sin(math.radians(ELEVATION_DEG))
    cz = CAMERA_DISTANCE * math.cos(math.radians(ELEVATION_DEG))
    fy, fz = TARGET_Y - cy, -cz
    ln = math.hypot(fy, fz)
    fy, fz = fy / ln, fz / ln
    uy, uz = -fz, fy
    vy, vz = GROUND_Y - cy, -cz
    zc = vy * fy + vz * fz
    yc = vy * uy + vz * uz
    ndc = yc / (zc * (SENSOR_HEIGHT_MM / 2.0) / FOCAL_MM)
    return 0.5 - ndc / 2.0


# ------------------------------------------------------------------------------------------ AuraModel
TIPOS = {  # nome: rotulo
    "NENHUMA": "Nenhuma", "BRILHO": "Brilho", "CHAMA": "Chama", "FAISCAS": "Faíscas", "RAIOS": "Raios",
    "ESTRELAS": "Estrelas", "BOLHAS": "Bolhas", "FUMACA": "Fumaça",
}
TIPO_ORDEM = ["NENHUMA", "BRILHO", "CHAMA", "FAISCAS", "RAIOS", "ESTRELAS", "BOLHAS", "FUMACA"]


def _argb(v):
    return ((v >> 16) & 255, (v >> 8) & 255, v & 255)


class Cor:
    def __init__(self, nome, rotulo, main, glow, edge, dark=False, rainbow=False):
        self.nome, self.rotulo = nome, rotulo
        self.main, self.glow, self.edge = _argb(main), _argb(glow), _argb(edge)
        self.dark, self.rainbow = dark, rainbow

    def main_at(self, t, ph=0.0):
        return rainbow_rgb(t, ph, 0.78, 0.95) if self.rainbow else self.main

    def glow_at(self, t, ph=0.0):
        return rainbow_rgb(t, ph, 0.42, 1.0) if self.rainbow else self.glow

    def edge_at(self, t, ph=0.0):
        return rainbow_rgb(t, ph, 0.9, 0.72) if self.rainbow else self.edge


def rainbow_rgb(t, phase, s, v):
    h = (t / RAINBOW_PERIOD_S + phase) * 360.0
    h = h % 360.0
    return hsv_to_rgb(h, s, v)


def hsv_to_rgb(h, s, v):
    hh = (((h % 360.0) + 360.0) % 360.0) / 60.0
    i = int(math.floor(hh))
    f = hh - i
    p, q, u = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    r, g, b = [(v, u, p), (q, v, p), (p, v, u), (p, q, v), (u, p, v), (v, p, q)][i % 6]
    return tuple(int(round(min(1.0, max(0.0, x)) * 255.0)) for x in (r, g, b))


CORES = [
    Cor("VERMELHO", "Vermelho", 0xE53935, 0xFF8A80, 0xB71C1C),
    Cor("LARANJA", "Laranja", 0xFB8C00, 0xFFC27A, 0xE65100),
    Cor("AMARELO", "Amarelo", 0xFBC02D, 0xFFF176, 0xF57F17),
    Cor("VERDE", "Verde", 0x43A047, 0x8BE59B, 0x2E7D32),
    Cor("CIANO", "Ciano", 0x00ACC1, 0x7FE3F0, 0x00838F),
    Cor("AZUL", "Azul", 0x1E88E5, 0x82B8FF, 0x1565C0),
    Cor("ROXO", "Roxo", 0x8E4EC6, 0xCBA0F5, 0x5E2CA5),
    Cor("ROSA", "Rosa", 0xEC407A, 0xFF9EC4, 0xC2185B),
    Cor("BRANCO", "Branco", 0xF4F6FA, 0xFFFFFF, 0x8FA3B5),
    Cor("PRETO", "Preto", 0x2A2A38, 0x8C8CB0, 0xD8D8EE, dark=True),
    Cor("DOURADO", "Dourado", 0xE2A82B, 0xFFE08A, 0x9C6B0A),
    Cor("PRATA", "Prata", 0xB4BFCC, 0xF1F4F8, 0x6F8296),
    Cor("ARCO_IRIS", "Arco-íris", 0xE53935, 0xFFB3C0, 0xB71C1C, rainbow=True),
]
COR = {c.nome: c for c in CORES}

# AuraDynamics.forMood: (intensity, speed)
MOOD = {"HAPPY": (1.2, 1.35), "NEUTRAL": (0.9, 1.0), "ATTENTION": (1.0, 1.15), "SAD": (0.5, 0.6)}


# ------------------------------------------------------------------------------------------ kotlin.random
class KRandom:
    """kotlin.random.Random(seed: Int) = XorWowRandom(seed, seed shr 31)."""
    M = 0xFFFFFFFF

    def __init__(self, seed):
        s1 = seed & self.M
        s2 = (seed >> 31) & self.M
        self.x, self.y, self.z, self.w = s1, s2, 0, 0
        self.v = (~s1) & self.M
        self.addend = ((s1 << 10) ^ (s2 >> 4)) & self.M
        for _ in range(64):
            self.next_int()

    def next_int(self):
        M = self.M
        t = self.x
        t ^= t >> 2
        self.x, self.y, self.z, self.w = self.y, self.z, self.w, self.v
        v = self.v
        self.v = ((v ^ ((v << 4) & M)) ^ (t ^ ((t << 1) & M))) & M
        self.addend = (self.addend + 362437) & M
        return (self.v + self.addend) & M

    def next_bits(self, n):
        return self.next_int() >> (32 - n)

    def next_float(self):
        return self.next_bits(24) / float(1 << 24)

    def next_boolean(self):
        return self.next_bits(1) != 0


def smooth(x):
    t = min(1.0, max(0.0, x))
    return t * t * (3.0 - 2.0 * t)


# ------------------------------------------------------------------------------------------ AuraSim
class AuraSim:
    def __init__(self, tipo, capacity=AURA_MAX_PARTICLES, seed=1):
        self.tipo = tipo
        self.cap = max(1, min(AURA_MAX_PARTICLES, capacity))
        c = self.cap
        self.alive = [False] * c
        self.x, self.y, self.vx, self.vy = [0.0] * c, [0.0] * c, [0.0] * c, [0.0] * c
        self.age, self.life, self.size, self.seed = [0.0] * c, [1.0] * c, [0.0] * c, [0.0] * c
        self.alive_count = 0
        self.rng = KRandom(seed)
        self.density = self.cap / float(AURA_MAX_PARTICLES)
        self.time = 0.0
        self.intensity, self.speed = 0.9, 1.0
        self.t_int, self.t_spd = 0.9, 1.0
        self.pulse = 0.0
        self.spawn_acc = 0.0
        self.bolt_pts = [0.0] * (AURA_MAX_BOLTS * AURA_BOLT_POINTS * 2)
        self.bolt_life = [0.0] * AURA_MAX_BOLTS
        self.bolt_max = [0.0] * AURA_MAX_BOLTS
        self.bolt_age = [0.0] * AURA_MAX_BOLTS
        self.bolt_step = [0] * AURA_MAX_BOLTS
        self.bolt_end = [0.0] * (AURA_MAX_BOLTS * 4)
        self.bolt_timer = 0.4

    # ---- pool
    def _spawn(self):
        idx = -1
        for i in range(self.cap):
            if not self.alive[i]:
                idx = i
                break
        if idx < 0:
            worst = -1.0
            for i in range(self.cap):
                frac = self.age[i] / max(self.life[i], 1e-4)
                if frac > worst:
                    worst, idx = frac, i
        else:
            self.alive_count += 1
        self.alive[idx] = True
        self.x[idx] = self.y[idx] = self.vx[idx] = self.vy[idx] = 0.0
        self.age[idx], self.life[idx], self.size[idx], self.seed[idx] = 0.0, 1.0, 0.0, 0.0
        return idx

    def _kill(self, i):
        if 0 <= i < self.cap and self.alive[i]:
            self.alive[i] = False
            self.alive_count -= 1

    # ---- API
    def set_targets(self, mood):
        self.t_int, self.t_spd = MOOD[mood]

    def update(self, dt_raw):
        dt_real = min(0.05, max(0.0, dt_raw))
        k = min(1.0, dt_real * 2.5)
        self.intensity += (self.t_int - self.intensity) * k
        self.speed += (self.t_spd - self.speed) * k
        dt = dt_real * self.speed
        self.time += dt
        self.pulse = max(0.0, self.pulse - dt_real * 1.7)
        if dt <= 0.0:
            return
        tp = self.tipo
        if tp in ("NENHUMA", "BRILHO"):
            return
        if tp == "RAIOS":
            self._update_bolts(dt)
            return
        if tp == "ESTRELAS":
            self._ensure_stars()
        else:
            self.spawn_acc += self._spawn_rate() * self.intensity * self.density * dt
            guard = 0
            while self.spawn_acc >= 1.0:
                if guard >= 8:
                    break
                guard += 1
                self.spawn_acc -= 1.0
                self._spawn_one()
            if self.spawn_acc > 4.0:
                self.spawn_acc = 0.0
        self._integrate(dt)

    def settle(self, mood, freeze_bolts=True):
        self.set_targets(mood)
        self.intensity, self.speed = self.t_int, self.t_spd
        self.pulse = 0.0
        for _ in range(90):
            self.update(1.0 / 30.0)
        if self.tipo == "RAIOS" and freeze_bolts:
            self.spawn_bolt()
            for b in range(AURA_MAX_BOLTS):
                if self.bolt_life[b] > 0.0:
                    self.bolt_life[b] = 1e9

    # ---- geometria
    def px(self, i):
        tp = self.tipo
        if tp == "ESTRELAS":
            return math.cos(self.x[i]) * (0.72 + 0.18 * self.seed[i])
        if tp == "FUMACA":
            return math.cos(self.x[i]) * self.smoke_radius(i)
        if tp == "BOLHAS":
            return self.x[i] + math.sin(self.age[i] * 2.4 + self.seed[i] * TAU) * 0.05
        return self.x[i]

    def py(self, i):
        if self.tipo == "ESTRELAS":
            return math.sin(self.x[i]) * 0.26 + self.y[i]
        return self.y[i]

    def depth(self, i):
        return math.sin(self.x[i]) if self.tipo == "ESTRELAS" else 0.0

    def smoke_radius(self, i):
        t = self.age[i] / max(self.life[i], 1e-4)
        return 0.28 + 0.5 * t

    def envelope(self, i):
        if self.tipo == "ESTRELAS":
            return 1.0
        t = min(1.0, max(0.0, self.age[i] / max(self.life[i], 1e-4)))
        return smooth(t / 0.15) * (1.0 - smooth((t - 0.55) / 0.45))

    # ---- interno
    def _spawn_rate(self):
        return {"CHAMA": 34.0, "FAISCAS": 22.0, "BOLHAS": 6.0, "FUMACA": 9.0}.get(self.tipo, 0.0)

    def _spawn_one(self):
        i = self._spawn()
        r = self.rng.next_float
        self.seed[i] = r()
        tp = self.tipo
        if tp == "CHAMA":
            self.x[i] = (r() + r() - 1.0) * 0.5
            self.y[i] = AURA_FEET_Y + 0.04
            self.vy[i] = 0.55 + r() * 0.5
            self.life[i] = 0.9 + r() * 0.7
            self.size[i] = 0.14 + r() * 0.13
        elif tp == "FAISCAS":
            self.x[i] = (r() + r() + r() - 1.5) * 0.9
            self.y[i] = -0.55 + r() * 0.8
            self.vx[i] = (r() - 0.5) * 0.12
            self.vy[i] = 0.25 + r() * 0.45
            self.life[i] = 0.8 + r() * 1.0
            self.size[i] = 0.018 + r() * 0.024
        elif tp == "BOLHAS":
            self.x[i] = (r() + r() - 1.0) * 0.62
            self.y[i] = AURA_FEET_Y + r() * 0.25
            self.vy[i] = 0.25 + r() * 0.25
            self.life[i] = 2.0 + r() * 1.2
            self.size[i] = 0.05 + r() * 0.09
        elif tp == "FUMACA":
            self.x[i] = r() * TAU
            self.y[i] = AURA_FEET_Y + r() * 0.2
            self.vx[i] = 0.9 + r() * 0.7
            self.vy[i] = 0.22 + r() * 0.18
            self.life[i] = 2.2 + r() * 1.0
            self.size[i] = 0.22 + r() * 0.12
        else:
            self._kill(i)

    def _ensure_stars(self):
        target = min(self.cap, max(3, int(10 * self.density + 0.5)))
        r = self.rng.next_float
        while self.alive_count < target:
            i = self._spawn()
            self.seed[i] = r()
            self.x[i] = r() * TAU
            self.vx[i] = (0.8 + r() * 0.8) * (1.0 if self.rng.next_boolean() else -1.0)
            self.y[i] = (r() - 0.3) * 0.5
            self.life[i] = 1e9
            self.size[i] = 0.05 + r() * 0.04

    def _integrate(self, dt):
        tp = self.tipo
        for i in range(self.cap):
            if not self.alive[i]:
                continue
            self.age[i] += dt
            if self.age[i] >= self.life[i]:
                self._kill(i)
                continue
            if tp == "CHAMA":
                self.vx[i] = math.cos(self.age[i] * 6.0 + self.seed[i] * TAU) * 0.18
                self.x[i] += self.vx[i] * dt
                self.x[i] *= (1.0 - 0.55 * dt)
                self.y[i] += self.vy[i] * dt
            elif tp in ("FAISCAS", "FUMACA"):
                self.x[i] += self.vx[i] * dt
                self.y[i] += self.vy[i] * dt
            elif tp == "BOLHAS":
                self.y[i] += self.vy[i] * dt
            elif tp == "ESTRELAS":
                self.x[i] += self.vx[i] * dt

    # ---- raios
    def _update_bolts(self, dt):
        self.bolt_timer -= dt
        if self.bolt_timer <= 0.0:
            self.spawn_bolt()
            self.bolt_timer = (0.5 + self.rng.next_float() * 0.9) / max(0.3, self.intensity)
        for b in range(AURA_MAX_BOLTS):
            if self.bolt_life[b] <= 0.0:
                continue
            self.bolt_life[b] -= dt
            self.bolt_age[b] += dt
            step = int(self.bolt_age[b] / 0.05)
            if step != self.bolt_step[b] and self.bolt_life[b] > 0.0:
                self.bolt_step[b] = step
                self._build_bolt(b)

    def spawn_bolt(self):
        slot = -1
        for b in range(AURA_MAX_BOLTS):
            if self.bolt_life[b] <= 0.0:
                slot = b
                break
        if slot < 0:
            oldest = -1.0
            for b in range(AURA_MAX_BOLTS):
                if self.bolt_age[b] > oldest:
                    oldest, slot = self.bolt_age[b], b
        th = self.rng.next_float() * TAU
        e = slot * 4
        self.bolt_end[e] = math.cos(th) * 1.0
        self.bolt_end[e + 1] = math.sin(th) * 0.85
        self.bolt_end[e + 2] = math.cos(th) * 0.38
        self.bolt_end[e + 3] = math.sin(th) * 0.34
        self.bolt_max[slot] = 0.18 + self.rng.next_float() * 0.12
        self.bolt_life[slot] = self.bolt_max[slot]
        self.bolt_age[slot] = 0.0
        self.bolt_step[slot] = 0
        self._build_bolt(slot)

    def _build_bolt(self, b):
        e = b * 4
        x0, y0, x1, y1 = self.bolt_end[e:e + 4]
        dx, dy = x1 - x0, y1 - y0
        ln = max(1e-3, math.sqrt(dx * dx + dy * dy))
        nx, ny = -dy / ln, dx / ln
        base = b * AURA_BOLT_POINTS * 2
        for k in range(AURA_BOLT_POINTS):
            f = k / (AURA_BOLT_POINTS - 1.0)
            edge = 0.0 if k in (0, AURA_BOLT_POINTS - 1) else 1.0
            j = (self.rng.next_float() - 0.5) * 0.2 * edge
            self.bolt_pts[base + k * 2] = x0 + dx * f + nx * j
            self.bolt_pts[base + k * 2 + 1] = y0 + dy * f + ny * j

    def active_bolts(self):
        return sum(1 for b in range(AURA_MAX_BOLTS) if self.bolt_life[b] > 0.0)


def nova_sim(tipo, mood="NEUTRAL", capacity=AURA_MAX_PARTICLES):
    """Como AuraCanvas: seed = ordinal*31+7 e settle() ao criar."""
    ordinal = TIPO_ORDEM.index(tipo) if tipo != "NENHUMA" else 0
    sim = AuraSim(tipo, capacity, seed=ordinal * 31 + 7)
    sim.settle(mood, freeze_bolts=False)
    sim.set_targets(mood)
    return sim


# ------------------------------------------------------------------------------------------ Canvas (Compose)
SS = 4  # supersampling das mascaras de caminho


class Canvas:
    """Fundo opaco (a aura e desenhada direto sobre o fundo do app, por isso Plus clareia o fundo)."""

    def __init__(self, size, bg):
        self.w = self.h = size
        self.px = np.empty((size, size, 3), np.float32)
        self.px[:] = np.array(bg, np.float32) / 255.0

    def _apply(self, x0, y0, cov, rgb, alpha, plus):
        if cov.size == 0:
            return
        a = (cov * min(1.0, max(0.0, alpha)))[..., None].astype(np.float32)
        reg = self.px[y0:y0 + cov.shape[0], x0:x0 + cov.shape[1]]
        c = np.asarray(rgb, np.float32) / 255.0
        if plus:
            np.minimum(1.0, reg + c * a, out=reg)
        else:
            reg *= (1.0 - a)
            reg += c * a

    def _box(self, x0, y0, x1, y1):
        x0, y0 = max(0, int(math.floor(x0))), max(0, int(math.floor(y0)))
        x1, y1 = min(self.w, int(math.ceil(x1))), min(self.h, int(math.ceil(y1)))
        return x0, y0, x1, y1

    def circle(self, cx, cy, rad, rgb, alpha, plus=False):
        x0, y0, x1, y1 = self._box(cx - rad - 1, cy - rad - 1, cx + rad + 2, cy + rad + 2)
        if x1 <= x0 or y1 <= y0 or alpha <= 0:
            return
        ys, xs = np.mgrid[y0:y1, x0:x1]
        d = np.hypot(xs + 0.5 - cx, ys + 0.5 - cy)
        cov = np.clip(rad + 0.5 - d, 0.0, 1.0)
        self._apply(x0, y0, cov, rgb, alpha, plus)

    def ring(self, cx, cy, rad, width, rgb, alpha, plus=False):
        o = rad + width / 2 + 2
        x0, y0, x1, y1 = self._box(cx - o, cy - o, cx + o, cy + o)
        if x1 <= x0 or y1 <= y0 or alpha <= 0:
            return
        ys, xs = np.mgrid[y0:y1, x0:x1]
        d = np.hypot(xs + 0.5 - cx, ys + 0.5 - cy)
        cov = np.clip(width / 2 + 0.5 - np.abs(d - rad), 0.0, 1.0)
        self._apply(x0, y0, cov, rgb, alpha, plus)

    def radial(self, cx, cy, rad, stops, plus=False, sx=1.0, sy=1.0):
        """Gradiente radial [(rgb, alpha) a 0, 0.5, 1.0] preenchendo um circulo de raio rad, com escala (sx, sy)
        em torno do centro. Interpolacao NAO pre-multiplicada (padrao do android.graphics.RadialGradient)."""
        x0, y0, x1, y1 = self._box(cx - rad * sx - 1, cy - rad * sy - 1, cx + rad * sx + 2, cy + rad * sy + 2)
        if x1 <= x0 or y1 <= y0:
            return
        ys, xs = np.mgrid[y0:y1, x0:x1]
        d = np.hypot((xs + 0.5 - cx) / sx, (ys + 0.5 - cy) / sy) / rad
        u = np.clip(d, 0.0, 1.0)
        (c0, a0), (c1, a1), (c2, a2) = stops
        seg2 = u > 0.5
        f = np.where(seg2, (u - 0.5) / 0.5, u / 0.5)[..., None]
        ca = np.where(seg2[..., None], np.array(c1, np.float32), np.array(c0, np.float32))
        cb = np.where(seg2[..., None], np.array(c2, np.float32), np.array(c1, np.float32))
        aa = np.where(seg2, a1, a0)
        ab = np.where(seg2, a2, a1)
        col = ca + (cb - ca) * f
        al = aa + (ab - aa) * f[..., 0]
        al = np.where(d <= 1.0, al, 0.0)
        a = al[..., None].astype(np.float32)
        reg = self.px[y0:y1, x0:x1]
        c = col / 255.0
        if plus:
            np.minimum(1.0, reg + c * a, out=reg)
        else:
            reg *= (1.0 - a)
            reg += c * a

    def _path_mask(self, pts, drawer, pad):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        x0, y0, x1, y1 = self._box(min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)
        if x1 <= x0 or y1 <= y0:
            return None
        im = Image.new("L", ((x1 - x0) * SS, (y1 - y0) * SS), 0)
        dr = ImageDraw.Draw(im)
        loc = [((px - x0) * SS, (py - y0) * SS) for px, py in pts]
        drawer(dr, loc)
        im = im.resize((x1 - x0, y1 - y0), Image.BOX)
        return x0, y0, np.asarray(im, np.float32) / 255.0

    def fill_poly(self, pts, rgb, alpha, plus=False):
        if alpha <= 0:
            return
        m = self._path_mask(pts, lambda dr, loc: dr.polygon(loc, fill=255), 2)
        if m:
            self._apply(m[0], m[1], m[2], rgb, alpha, plus)

    def stroke_poly(self, pts, width, rgb, alpha, plus=False):
        if alpha <= 0:
            return

        def drawer(dr, loc):
            wpx = max(1, int(round(width * SS)))
            dr.line(loc, fill=255, width=wpx, joint="curve")
            rr = wpx / 2.0
            for x, y in loc:  # pontas/juntas arredondadas (StrokeCap.Round / StrokeJoin.Round)
                dr.ellipse([x - rr, y - rr, x + rr, y + rr], fill=255)

        m = self._path_mask(pts, drawer, width + 2)
        if m:
            self._apply(m[0], m[1], m[2], rgb, alpha, plus)


# ------------------------------------------------------------------------------------------ AuraLayer
def lum(rgb):
    return (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]) / 255.0


def body_rgb(cor, t, ph, additive):
    m = cor.main_at(t, ph)
    return cor.edge_at(t, ph) if (not additive and lum(m) > 0.8) else m


def hot_rgb(cor, t, ph, additive):
    return cor.glow_at(t, ph) if (additive and not cor.dark) else body_rgb(cor, t, ph, additive)


def _bez(p0, p1, p2, p3, n=14):
    out = []
    for k in range(1, n + 1):
        u = k / n
        a, b, c, d = (1 - u) ** 3, 3 * (1 - u) ** 2 * u, 3 * (1 - u) * u * u, u ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def flame(cv, bx, by, w, h, lean, rgb, alpha, plus):
    tx = bx + lean
    pts = [(tx, by - h)]
    pts += _bez((tx, by - h), (bx + w * 0.25 + lean * 0.5, by - h * 0.55), (bx + w, by - h * 0.25), (bx, by))
    pts += _bez((bx, by), (bx - w, by - h * 0.25), (bx - w * 0.25 + lean * 0.5, by - h * 0.55), (tx, by - h))
    cv.fill_poly(pts, rgb, min(1.0, max(0.0, alpha)), plus)


def star4(cv, x, y, s, rot, rgb, alpha, plus):
    pts = []
    for k in range(8):
        a = rot + k * (math.pi / 4.0)
        rr = s if k % 2 == 0 else s * 0.38
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    cv.fill_poly(pts, rgb, min(1.0, max(0.0, alpha)), plus)


def glow_dot(cv, x, y, rad, rgb, alpha, plus):
    if rad < 0.5 or alpha <= 0.01:
        return
    cv.circle(x, y, rad, rgb, min(1.0, alpha * 0.22), plus)
    cv.circle(x, y, rad * 0.6, rgb, min(1.0, alpha * 0.38), plus)
    cv.circle(x, y, rad * 0.28, rgb, min(1.0, alpha * 0.85), plus)


def clamp01(v):
    return min(1.0, max(0.0, v))


def draw_aura(cv, sim, cor, additive, lift_world=0.0):
    w = h = cv.w
    unit = min(w, h) / VISIBLE_HEIGHT
    r = 0.5 * MODEL_SIZE * unit / AURA_HEAD_Y
    cx = w / 2.0
    ground_y = h * ground_screen_fraction()
    cy = ground_y - 0.5 * MODEL_SIZE * unit - lift_world * unit * 0.8

    t = sim.time
    pulse = sim.pulse
    inten = sim.intensity * (1.0 + 0.5 * min(1.0, pulse))
    a_mul = (1.0 if additive else 1.3) * inten
    glow_plus = additive
    body_plus = glow_plus if not cor.dark else False
    rim_plus = glow_plus if not (cor.dark and not additive) else False

    body = body_rgb(cor, t, 0.0, additive)
    hot = hot_rgb(cor, t, 0.0, additive)
    rim = cor.edge_at(t, 0.0)
    breath = 0.5 + 0.5 * math.sin(t * TAU / 2.8)

    main = sim.tipo == "BRILHO"
    halo_k = 1.0 if main else 0.5
    halo_r = r * (0.92 + 0.07 * breath + 0.18 * min(1.0, pulse))
    halo_a = clamp01((0.34 + 0.16 * breath) * a_mul * halo_k)
    core = body if cor.dark else hot
    stops = [(core, halo_a), (body, halo_a * 0.55), ((0, 0, 0), 0.0)]
    if sim.tipo == "CHAMA":
        cv.radial(cx, cy, halo_r, stops, body_plus, sx=0.8, sy=1.3)
    else:
        cv.radial(cx, cy, halo_r, stops, body_plus)
    if main:
        cv.ring(cx, cy, halo_r * 0.86, r * 0.02, rim, clamp01(0.30 * a_mul * (0.7 + 0.3 * breath)), rim_plus)

    if pulse > 0.03:
        p = min(1.0, pulse)
        cv.ring(cx, cy, r * (0.75 + 0.5 * (1.0 - p)), r * 0.025, rim, clamp01(p * 0.55), rim_plus)

    tp = sim.tipo
    cap = sim.cap
    if tp == "CHAMA":
        for i in range(cap):
            if not sim.alive[i]:
                continue
            u = sim.age[i] / sim.life[i]
            env = sim.envelope(i)
            ph = sim.seed[i]
            fw = sim.size[i] * r * (1.0 - 0.7 * u)
            fh = fw * 3.4 * (1.0 - 0.2 * u)
            bx = cx + sim.px(i) * r
            by = cy - sim.py(i) * r
            lean = sim.vx[i] * r * 0.6
            flame(cv, bx, by, fw, fh, lean, body_rgb(cor, t, ph, additive), env * 0.55 * a_mul, body_plus)
            flame(cv, bx, by - fh * 0.04, fw * 0.55, fh * 0.62, lean * 0.6, hot_rgb(cor, t, ph, additive),
                  env * 0.75 * a_mul, glow_plus)
    elif tp == "FAISCAS":
        for i in range(cap):
            if not sim.alive[i]:
                continue
            ph = sim.seed[i]
            s = max(0.0, math.sin(t * 8.0 + ph * TAU))
            b = 0.25 + 0.75 * s * s
            a = sim.envelope(i) * b * a_mul
            x = cx + sim.px(i) * r
            y = cy - sim.py(i) * r
            rad = sim.size[i] * r * (1.0 + 0.5 * b)
            glow_dot(cv, x, y, rad * 2.2, hot_rgb(cor, t, ph, additive), a, glow_plus)
            if additive and b > 0.7:
                cv.circle(x, y, rad * 0.45, (255, 255, 255), clamp01(a * 0.8), glow_plus)
    elif tp == "RAIOS":
        w1, w2, w3 = r * 0.075, r * 0.032, r * 0.012
        core_c = (255, 255, 255) if additive else cor.edge_at(t, 0.1)
        for b in range(AURA_MAX_BOLTS):
            life = sim.bolt_life[b]
            if life <= 0.0:
                continue
            fade = min(1.0, life / sim.bolt_max[b])
            flick = 0.6 if (int(t * 40.0) % 3) == 0 else 1.0
            a = (0.35 + 0.65 * fade) * flick * a_mul
            base = b * AURA_BOLT_POINTS * 2
            pts = [(cx + sim.bolt_pts[base + k * 2] * r, cy - sim.bolt_pts[base + k * 2 + 1] * r)
                   for k in range(AURA_BOLT_POINTS)]
            cv.stroke_poly(pts, w1, body, clamp01(a * 0.30), glow_plus)
            cv.stroke_poly(pts, w2, hot, clamp01(a * 0.65), glow_plus)
            cv.stroke_poly(pts, w3, core_c, clamp01(a), glow_plus)
    elif tp == "ESTRELAS":
        for i in range(cap):
            if not sim.alive[i]:
                continue
            ph = sim.seed[i]
            d = sim.depth(i)
            tw = 0.65 + 0.35 * math.sin(t * 5.0 + ph * TAU)
            x = cx + sim.px(i) * r
            y = cy - sim.py(i) * r
            s = sim.size[i] * r * (1.0 + 0.35 * d) * (0.9 + 0.2 * tw)
            a = (0.55 + 0.45 * tw) * a_mul * (0.75 + 0.25 * d)
            hc = hot_rgb(cor, t, ph, additive)
            glow_dot(cv, x, y, s * 2.2, hc, a * 0.6, glow_plus)
            star4(cv, x, y, s, t * 0.8 + ph * TAU, hc, a, glow_plus)
    elif tp == "BOLHAS":
        sw = r * 0.012
        for i in range(cap):
            if not sim.alive[i]:
                continue
            u = sim.age[i] / sim.life[i]
            env = sim.envelope(i)
            ph = sim.seed[i]
            x = cx + sim.px(i) * r
            y = cy - sim.py(i) * r
            rad = sim.size[i] * r * (0.75 + 0.45 * u)
            cv.circle(x, y, rad, body_rgb(cor, t, ph, additive), clamp01(env * 0.16 * a_mul), body_plus)
            cv.ring(x, y, rad, sw, cor.edge_at(t, ph), clamp01(env * 0.75 * a_mul), rim_plus)
            cv.circle(x - rad * 0.35, y - rad * 0.35, rad * 0.2, (255, 255, 255), clamp01(env * 0.8), False)
    elif tp == "FUMACA":
        sw = r * 0.008
        for i in range(cap):
            if not sim.alive[i]:
                continue
            u = sim.age[i] / sim.life[i]
            env = sim.envelope(i)
            ph = sim.seed[i]
            x = cx + sim.px(i) * r
            y = cy - sim.py(i) * r
            rad = sim.size[i] * r * (1.0 + 1.2 * u)
            c = body_rgb(cor, t, ph, additive)
            a = clamp01(env * 0.30 * a_mul)
            cv.circle(x, y, rad, c, a)
            cv.circle(x, y, rad * 0.7, c, a)
            cv.circle(x, y, rad * 0.4, c, clamp01(a * 0.8))
            cv.ring(x, y, rad, sw, cor.edge_at(t, ph), clamp01(env * 0.22 * a_mul), rim_plus)


# ------------------------------------------------------------------------------------------ composicao
BG_ESCURO = (0x10, 0x14, 0x0F)  # darkColorScheme.surface
BG_CLARO = (0xF7, 0xFB, 0xF2)  # lightColorScheme.surface
MASC_DIR = pathlib.Path("/tmp/auras/mascotes")
_cache = {}


def mascote(nome, size):
    k = (nome, size)
    if k not in _cache:
        im = Image.open(MASC_DIR / f"{nome}.png").convert("RGBA")
        if im.size[0] != size:
            im = im.resize((size, size), Image.LANCZOS)
        _cache[k] = np.asarray(im, np.float32) / 255.0
    return _cache[k]


def quadro(sim, cor, escuro, mascote_nome, size, com_aura=True):
    cv = Canvas(size, BG_ESCURO if escuro else BG_CLARO)
    if com_aura:
        draw_aura(cv, sim, cor, additive=escuro)
    m = mascote(mascote_nome, size)
    a = m[..., 3:4]
    out = cv.px * (1 - a) + m[..., :3] * a
    return Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8), "RGB")


def avancar(sim, segundos, passo=1 / 60):
    for _ in range(int(round(segundos / passo))):
        sim.update(passo)


def melhor_instante(tipo, cor_nome, mood="NEUTRAL"):
    """Raios sao esporadicos: acha um instante com raios visiveis (e fora da piscada) para a imagem estatica."""
    sim = nova_sim(tipo, mood)
    melhor, estado = -1, None
    import copy
    for n in range(600):
        sim.update(1 / 60)
        if tipo != "RAIOS":
            return sim
        pisca = (int(sim.time * 40.0) % 3) == 0
        score = sim.active_bolts() * 10 + sum(min(1.0, sim.bolt_life[b] / sim.bolt_max[b]) for b in range(3) if sim.bolt_life[b] > 0)
        if not pisca and score > melhor:
            melhor, estado = score, copy.deepcopy(sim)
    return estado


# ------------------------------------------------------------------------------------------ fontes / grades
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTE_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def fonte(tam, bold=False):
    return ImageFont.truetype(FONTE_B if bold else FONTE, tam)


def texto_centro(dr, cx, y, txt, f, fill):
    w = dr.textlength(txt, font=f)
    dr.text((cx - w / 2, y), txt, font=f, fill=fill)


def grade(celulas, cols, cel, titulo, escuro=True, rodape=None, topo=64):
    """celulas: lista de (Image, rotulo, subrotulo)."""
    rows = math.ceil(len(celulas) / cols)
    lab = 64
    bg = BG_ESCURO if escuro else BG_CLARO
    fg = (235, 240, 232) if escuro else (30, 40, 30)
    sub = (150, 160, 150) if escuro else (90, 100, 90)
    W, H = cols * cel, topo + rows * (cel + lab) + (30 if rodape else 0)
    im = Image.new("RGB", (W, H), tuple(int(v * 0.8) for v in bg) if escuro else (235, 240, 230))
    dr = ImageDraw.Draw(im)
    dr.text((18, 16), titulo, font=fonte(26, True), fill=fg)
    for n, (img, rot, sr) in enumerate(celulas):
        c, rw = n % cols, n // cols
        x, y = c * cel, topo + rw * (cel + lab)
        im.paste(img.resize((cel, cel), Image.LANCZOS) if img.size[0] != cel else img, (x, y))
        texto_centro(dr, x + cel / 2, y + cel + 6, rot, fonte(22, True), fg)
        if sr:
            texto_centro(dr, x + cel / 2, y + cel + 34, sr, fonte(16), sub)
    if rodape:
        dr.text((18, H - 26), rodape, font=fonte(14), fill=sub)
    return im


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/auras")
    out.mkdir(parents=True, exist_ok=True)
    # --- 1) 7 tipos, cada um num mascote e numa cor diferente (+ "Nenhuma" como referencia)
    plano = [
        ("BRILHO", "DOURADO", "unicornio_classico"),
        ("CHAMA", "LARANJA", "dragao_negro"),
        ("FAISCAS", "AMARELO", "pato_psicopato"),
        ("RAIOS", "AZUL", "gato_mago"),
        ("ESTRELAS", "ROSA", "coruja_noturna"),
        ("BOLHAS", "CIANO", "pinguim_classico"),
        ("FUMACA", "ROXO", "slime_classico"),
    ]
    S = 400
    cel = []
    for tipo, cor, masc in plano:
        sim = melhor_instante(tipo, cor) if tipo == "RAIOS" else nova_sim(tipo)
        if tipo != "RAIOS":
            avancar(sim, 1.5)
        cel.append((quadro(sim, COR[cor], True, masc, S), TIPOS[tipo], f"{COR[cor].rotulo}  ·  {masc.split('_')[0]}"))
    cel.append((quadro(nova_sim("BRILHO"), COR["DOURADO"], True, "unicornio_classico", S, com_aura=False),
                "Nenhuma", "sem aura (referência)"))
    grade(cel, 4, S, "Auras · 7 tipos (tema escuro, humor neutro)").save(out / "auras_tipos.png")

    # --- 2) 13 cores num mesmo tipo e mascote
    S2 = 300
    for tipo, masc, arq in (("BRILHO", "slime_classico", "auras_cores.png"),
                            ("CHAMA", "unicornio_classico", "auras_cores_chama.png"),
                            ("ESTRELAS", "pinguim_classico", "auras_cores_estrelas.png")):
        cel = []
        for c in CORES:
            sim = nova_sim(tipo)
            avancar(sim, 1.5)
            cel.append((quadro(sim, c, True, masc, S2), c.rotulo, None))
        grade(cel, 5, S2, f"Auras · 13 cores (tipo {TIPOS[tipo]}, tema escuro)").save(out / arq)

    # --- 3) claro x escuro
    S3 = 340
    pares = [("BRILHO", "DOURADO", "unicornio_classico"), ("CHAMA", "LARANJA", "dragao_negro"),
             ("RAIOS", "ROXO", "pato_psicopato"), ("BOLHAS", "CIANO", "slime_classico"),
             ("FUMACA", "PRETO", "pinguim_classico")]
    linhas = []
    for escuro in (False, True):
        cel = []
        for tipo, cor, masc in pares:
            sim = melhor_instante(tipo, cor)
            if tipo != "RAIOS":
                avancar(sim, 1.5)
            cel.append((quadro(sim, COR[cor], escuro, masc, S3), f"{TIPOS[tipo]} · {COR[cor].rotulo}", None))
        linhas.append(grade(cel, 5, S3, "Tema ESCURO (Plus / aditivo)" if escuro else "Tema CLARO (SrcOver, alpha x1.3)", escuro=escuro))
    im = Image.new("RGB", (linhas[0].width, linhas[0].height + linhas[1].height))
    im.paste(linhas[0], (0, 0))
    im.paste(linhas[1], (0, linhas[0].height))
    im.save(out / "auras_claro_escuro.png")

    # --- 4) GIFs
    gifs = [("CHAMA", "LARANJA", "dragao_fogo", True), ("RAIOS", "ROXO", "pato_psicopato", True),
            ("ESTRELAS", "ARCO_IRIS", "unicornio_classico", True), ("BOLHAS", "CIANO", "pinguim_classico", True)]
    for tipo, cor, masc, escuro in gifs:
        S4, fps, dur = 360, 20, 2.0
        sim = nova_sim(tipo, "HAPPY" if tipo == "ESTRELAS" else "NEUTRAL")
        avancar(sim, 1.0)
        if tipo == "RAIOS":  # raios sao esporadicos: escolhe a janela de 2 s com mais raios visiveis
            import copy
            melhor, escolhida = -1, sim
            for _ in range(40):
                avancar(sim, 0.25)
                teste, score = copy.deepcopy(sim), 0
                for _ in range(int(fps * dur)):
                    score += teste.active_bolts()
                    avancar(teste, 1.0 / fps)
                if score > melhor:
                    melhor, escolhida = score, copy.deepcopy(sim)
            sim = escolhida
        frames = []
        for _ in range(int(fps * dur)):
            frames.append(quadro(sim, COR[cor], escuro, masc, S4))
            avancar(sim, 1.0 / fps)
        pal = Image.new("RGB", (S4 * 4, S4 * 2))
        for k in range(8):
            pal.paste(frames[k * len(frames) // 8], ((k % 4) * S4, (k // 4) * S4))
        pal = pal.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        q = [f.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG) for f in frames]
        nome = f"aura_{tipo.lower()}_{cor.lower()}.gif"
        q[0].save(out / nome, save_all=True, append_images=q[1:], duration=int(1000 / fps), loop=0, optimize=False)
        print(nome)


if __name__ == "__main__":
    main()
