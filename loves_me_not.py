"""
Loves me, loves me not - pixel art en pygame.
Installation : pip install pygame
Contrôles : clic / Espace = arracher un pétale, R = recommencer, Échap = quitter
"""
import math
import random
import sys

import pygame

W, H, SCALE = 180, 240, 3  # résolution interne (pixel art) et zoom
N_PETALS = 12
CX, CY = 90, 108  # centre de la fleur
STEM_BOTTOM = (90, 208)
LOVES_COLOR = (255, 143, 192)  # #ff8fc0
NOT_COLOR = (169, 188, 255)  # #a9bcff
IDLE_COLOR = (192, 224, 36)

pygame.init()
info = pygame.display.Info()
if info.current_w > 0 and info.current_h > 0:
    start_scale = max(1, int(min(info.current_w * 0.8 // W, info.current_h * 0.8 // H)))
else:
    start_scale = SCALE
screen = pygame.display.set_mode((W * start_scale, H * start_scale), pygame.RESIZABLE)
pygame.display.set_caption("Loves me, loves me not")
buf = pygame.Surface((W, H))
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas,couriernew,monospace", 18, bold=True)
small_font = pygame.font.SysFont("consolas,couriernew,monospace", 10, bold=True)

# ---------- décor statique ----------
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def make_background():
    bg = pygame.Surface((W, H))
    top, bottom = (8, 12, 58), (110, 70, 150)
    bands = 7
    for y in range(H):
        t = min(1.0, y / (H * 0.8))
        v = t * bands
        i = int(v)
        frac = v - i
        for x in range(W):
            k = i + (1 if frac > BAYER[y % 4][x % 4] / 16 else 0)
            bg.set_at((x, y), lerp(top, bottom, min(k, bands) / bands))
    # collines
    for x in range(W):
        y1 = int(172 + 9 * math.sin(x * 0.035) + 5 * math.sin(x * 0.09 + 1))
        pygame.draw.line(bg, (28, 38, 110), (x, y1), (x, H))
        y2 = int(190 + 4 * math.sin(x * 0.06 + 2))
        pygame.draw.line(bg, (20, 70, 50), (x, y2), (x, H))
    # sol
    pygame.draw.rect(bg, (30, 90, 40), (0, 200, W, H - 200))
    return bg


random.seed(4)
BG = make_background()
STARS = [(random.randint(2, W - 2), random.randint(2, 120), random.random() * 6.28)
         for _ in range(45)]
GRASS = sorted(
    [(random.randint(0, W), random.randint(194, 232), random.randint(3, 9),
      random.choice([(60, 150, 60), (40, 120, 50), (90, 180, 70)]),
      random.random() * 6.28)
     for _ in range(140)],
    key=lambda g: g[1])
random.seed()

# ---------- sprites ----------
PETAL_DIST = 15  # distance centre de la fleur -> centre du pétale
PETAL_A, PETAL_B = 11.5, 4.8  # demi-longueur, demi-largeur
PETAL_SIZE = 28
ANGLE_STEPS = 48  # rotations pré-calculées (look pixel art)

PALETTES = {
    # remplissage, ombre, nervure, contour
    "white": ((255, 250, 244), (232, 220, 232), (255, 214, 230), (176, 150, 182)),
    "hover": ((255, 255, 236), (240, 238, 210), (255, 236, 200), IDLE_COLOR),
    "loves": ((255, 214, 232), (246, 180, 210), (255, 238, 246), (200, 90, 140)),
    "not": ((222, 230, 255), (190, 204, 250), (240, 244, 255), (100, 116, 190)),
}
_petal_cache = {}


def petal_sprite(angle, palette="white"):
    step = round(angle / (2 * math.pi) * ANGLE_STEPS) % ANGLE_STEPS
    key = (step, palette)
    if key in _petal_cache:
        return _petal_cache[key]
    fill, shade, vein, edge = PALETTES[palette]
    a = step * 2 * math.pi / ANGLE_STEPS
    ca, sa = math.cos(a), math.sin(a)
    c = PETAL_SIZE / 2 - 0.5
    cells = {}
    for y in range(PETAL_SIZE):
        for x in range(PETAL_SIZE):
            dx, dy = x - c, y - c
            u = dx * ca + dy * sa  # le long du pétale (+ = pointe)
            v = -dx * sa + dy * ca  # en travers
            t = (u + PETAL_A) / (2 * PETAL_A)  # 0 = base, 1 = pointe
            b = PETAL_B * (0.5 + 0.5 * min(1.0, t * 1.4))  # base plus étroite
            if (u / PETAL_A) ** 2 + (v / b) ** 2 <= 1:
                cells[(x, y)] = (u, v, t)
    surf = pygame.Surface((PETAL_SIZE, PETAL_SIZE), pygame.SRCALPHA)
    for (x, y), (u, v, t) in cells.items():
        if any((x + ox, y + oy) not in cells for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            col = edge
        elif abs(v) < 0.6 and t < 0.7:
            col = vein
        elif t < 0.45 and t * 2.2 < BAYER[y % 4][x % 4] / 16 + 0.5:
            col = shade
        else:
            col = fill
        surf.set_at((x, y), col)
    _petal_cache[key] = surf
    return surf


def make_center(r=7):
    size = r * 2 + 1
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    for y in range(size):
        for x in range(size):
            dx, dy = x - r, y - r
            d = math.hypot(dx, dy)
            if d > r + 0.3:
                continue
            if d > r - 0.9:
                col = (190, 110, 30)
            elif dx + dy > 2 and BAYER[y % 4][x % 4] < 8:
                col = (225, 150, 30)
            elif (x + 2 * y) % 4 == 0 and d < r - 2:
                col = (215, 140, 35)
            else:
                col = (255, 200, 50)
            if -4 <= dx <= -2 and -4 <= dy <= -2 and dx + dy <= -5:
                col = (255, 244, 170)
            surf.set_at((x, y), col)
    return surf


CENTER = make_center()

HEART = [".X.X.",
         "XXXXX",
         "XXXXX",
         ".XXX.",
         "..X.."]


def draw_heart(surf, x, y, col):
    for j, row in enumerate(HEART):
        for i, ch in enumerate(row):
            if ch == "X":
                surf.set_at((int(x) + i - 2, int(y) + j - 2), col)


def draw_text(surf, text, f, col, cx, y):
    """Texte non anti-aliasé, centré, avec contour sombre d'1 px."""
    img = f.render(text, False, col)
    shadow = f.render(text, False, (20, 10, 40))
    x = cx - img.get_width() // 2
    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1)):
        surf.blit(shadow, (x + ox, y + oy))
    surf.blit(img, (x, y))


# ---------- jeu ----------
class Game:
    def __init__(self):
        self.t = 0.0
        self.reset()

    def reset(self):
        n = random.randint(N_PETALS - 3, N_PETALS + 1)  # suspense : parité inconnue
        offset = random.random() * 2 * math.pi
        self.petals = [{"angle": offset + i * 2 * math.pi / n, "alive": True} for i in range(n)]
        self.falling = []
        self.particles = []
        self.plucked = 0
        self.message = None
        self.msg_color = IDLE_COLOR
        self.msg_time = -10.0
        self.done = False
        self.done_time = 0.0
        self.wob = [0.0, 0.0]  # décalage de la tête (ressort)
        self.wob_v = [0.0, 0.0]
        self.droop = 0.0
        self.hover = None

    # --- géométrie ---
    def head(self):
        sway = math.sin(self.t * 1.2) * 1.2
        return CX + sway + self.wob[0], CY + self.wob[1] + self.droop * 6

    def petal_center(self, p):
        hx, hy = self.head()
        a = p["angle"] + self.droop * 0.25 * math.cos(p["angle"])
        return hx + math.cos(a) * PETAL_DIST, hy + math.sin(a) * PETAL_DIST

    def nearest_petal(self, pos, max_dist=None):
        best, best_d = None, float("inf")
        for p in self.petals:
            if not p["alive"]:
                continue
            px, py = self.petal_center(p)
            d = math.hypot(px - pos[0], py - pos[1])
            if d < best_d:
                best, best_d = p, d
        if max_dist is not None and best_d > max_dist:
            return None
        return best

    # --- actions ---
    def pluck(self, petal=None):
        if self.done:
            if self.t - self.done_time > 0.6:
                self.reset()
            return
        alive = [p for p in self.petals if p["alive"]]
        if not alive:
            return
        if petal is None or not petal["alive"]:
            petal = random.choice(alive)
        petal["alive"] = False
        self.plucked += 1
        loves = self.plucked % 2 == 1
        self.message = "loves me" if loves else "loves me not"
        self.msg_color = LOVES_COLOR if loves else NOT_COLOR
        self.msg_time = self.t

        px, py = self.petal_center(petal)
        a = petal["angle"]
        self.falling.append({
            "x": px, "y": py, "vx": math.cos(a) * 0.7, "vy": math.sin(a) * 0.5 - 0.9,
            "angle": a, "spin": random.uniform(-0.12, 0.12), "phase": random.random() * 6.28,
            "ground": random.uniform(204, 228), "landed": False,
            "palette": "loves" if loves else "not",
        })
        # la tête recule à l'opposé du pétale arraché
        self.wob_v[0] -= math.cos(a) * 1.4
        self.wob_v[1] -= math.sin(a) * 1.4
        hx, hy = self.head()
        for _ in range(10):
            ang = random.random() * 2 * math.pi
            sp = random.uniform(0.4, 1.4)
            self.particles.append({"kind": "spark", "x": hx + math.cos(a) * 7, "y": hy + math.sin(a) * 7,
                                   "vx": math.cos(ang) * sp, "vy": math.sin(ang) * sp,
                                   "life": random.uniform(0.4, 0.8), "col": self.msg_color})

        if len(alive) == 1:
            self.done = True
            self.done_time = self.t

    # --- mise à jour ---
    def update(self, dt, mouse=None):
        self.t += dt
        f = dt * 60  # facteur par rapport à 60 fps

        for i in range(2):  # ressort amorti de la tête
            self.wob_v[i] += (-0.08 * self.wob[i] - 0.12 * self.wob_v[i]) * f
            self.wob[i] += self.wob_v[i] * f

        sad = self.done and self.plucked % 2 == 0
        self.droop += ((1.0 if sad else 0.0) - self.droop) * min(1.0, 0.03 * f)

        self.hover = None if self.done or mouse is None else self.nearest_petal(mouse, 14)

        for fp in self.falling:
            if fp["landed"]:
                continue
            fp["vy"] = min(fp["vy"] + 0.035 * f, 0.55)
            fp["vx"] += math.sin(self.t * 3 + fp["phase"]) * 0.02 * f
            fp["vx"] *= 0.985 ** f
            fp["x"] += fp["vx"] * f
            fp["y"] += fp["vy"] * f
            fp["angle"] += fp["spin"] * f
            if fp["y"] >= fp["ground"] and fp["vy"] > 0:
                fp["y"] = fp["ground"]
                fp["landed"] = True
                fp["angle"] = random.choice([0, math.pi]) + random.uniform(-0.3, 0.3)

        # effets de fin
        if self.done:
            since = self.t - self.done_time
            if not sad and since < 4 and random.random() < 0.25 * f:
                hx, hy = self.head()
                self.particles.append({"kind": "heart", "x": hx + random.uniform(-25, 25),
                                       "y": hy + random.uniform(-5, 20), "vx": 0,
                                       "vy": random.uniform(-0.5, -0.25),
                                       "life": random.uniform(1.5, 2.5), "phase": random.random() * 6.28,
                                       "col": random.choice([LOVES_COLOR, (255, 90, 140), (255, 200, 220)])})
            if sad and since < 5 and random.random() < 0.6 * f:
                self.particles.append({"kind": "drop", "x": random.uniform(0, W), "y": -2,
                                       "vx": -0.3, "vy": random.uniform(2.0, 2.8),
                                       "life": 3.0, "col": NOT_COLOR})

        for p in self.particles:
            p["life"] -= dt
            if p["kind"] == "heart":
                p["x"] += math.sin(self.t * 2 + p["phase"]) * 0.3 * f
            elif p["kind"] == "spark":
                p["vy"] += 0.04 * f
            p["x"] += p["vx"] * f
            p["y"] += p["vy"] * f
        self.particles = [p for p in self.particles
                          if p["life"] > 0 and -10 < p["y"] < H + 5
                          and not (p["kind"] == "drop" and p["y"] > 200 + (p["x"] % 30))]

    # --- rendu ---
    def draw(self, surf):
        surf.blit(BG, (0, 0))
        t = self.t

        # étoiles qui scintillent
        for x, y, ph in STARS:
            b = 0.5 + 0.5 * math.sin(t * 2 + ph)
            col = lerp((60, 60, 120), (255, 255, 230), b)
            surf.set_at((x, y), col)
            if b > 0.93:
                for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    surf.set_at((x + ox, y + oy), lerp((40, 40, 100), col, 0.6))

        hx, hy = self.head()
        back_grass = [g for g in GRASS if g[1] < STEM_BOTTOM[1]]
        front_grass = [g for g in GRASS if g[1] >= STEM_BOTTOM[1]]
        self.draw_grass(surf, back_grass)

        # pétales tombés au sol (derrière l'herbe de devant)
        for fp in self.falling:
            if fp["landed"]:
                self.blit_petal(surf, fp["x"], fp["y"], fp["angle"], fp["palette"])

        # tige (courbe de Bézier) + feuilles
        x0, y0 = STEM_BOTTOM
        x2, y2 = hx, hy + 6
        x1, y1 = CX - 8, 165
        pts = []
        for i in range(61):
            s = i / 60
            bx = (1 - s) ** 2 * x0 + 2 * (1 - s) * s * x1 + s * s * x2
            by = (1 - s) ** 2 * y0 + 2 * (1 - s) * s * y1 + s * s * y2
            pts.append((bx, by))
        for bx, by in pts:
            surf.set_at((int(bx), int(by)), (70, 160, 60))
            surf.set_at((int(bx) + 1, int(by)), (40, 110, 45))
        for s_idx, side in ((22, -1), (36, 1)):
            lx, ly = pts[s_idx]
            lx = int(lx) + (0 if side < 0 else 1)
            ly = int(ly)
            tip = (lx + side * 13, ly - 7 + math.sin(t * 1.5 + side) * 1.0)
            poly = [(lx, ly), (lx + side * 5, ly - 6), tip, (lx + side * 8, ly + 1)]
            pygame.draw.polygon(surf, (70, 160, 60), poly)
            pygame.draw.polygon(surf, (40, 110, 45), poly, 1)
            pygame.draw.line(surf, (110, 190, 80), (lx, ly), (int(tip[0] - side * 3), int(tip[1] + 1)))

        # pétales vivants, puis le cœur de la fleur
        for p in self.petals:
            if p["alive"]:
                px, py = self.petal_center(p)
                pal = "hover" if p is self.hover else "white"
                self.blit_petal(surf, px, py, p["angle"], pal)
        surf.blit(CENTER, (round(hx) - 7, round(hy) - 7))
        if self.done and self.plucked % 2 == 1:  # joues roses
            surf.set_at((round(hx) - 4, round(hy) + 2), (255, 120, 150))
            surf.set_at((round(hx) + 4, round(hy) + 2), (255, 120, 150))

        # pétales en vol
        for fp in self.falling:
            if not fp["landed"]:
                self.blit_petal(surf, fp["x"], fp["y"], fp["angle"], fp["palette"])

        self.draw_grass(surf, front_grass)

        # particules
        for p in self.particles:
            if p["kind"] == "heart":
                draw_heart(surf, p["x"], p["y"], p["col"])
            elif p["kind"] == "drop":
                x, y = int(p["x"]), int(p["y"])
                if 0 <= x < W and 0 <= y < H - 1:
                    surf.set_at((x, y), p["col"])
                    surf.set_at((x, y + 1), lerp(p["col"], (60, 60, 140), 0.5))
            else:
                x, y = int(p["x"]), int(p["y"])
                if 0 <= x < W and 0 <= y < H:
                    surf.set_at((x, y), p["col"])

        self.draw_ui(surf)

    def blit_petal(self, surf, x, y, angle, palette):
        img = petal_sprite(angle, palette)
        surf.blit(img, (round(x - PETAL_SIZE / 2), round(y - PETAL_SIZE / 2)))

    def draw_grass(self, surf, blades):
        for x, y, h, col, ph in blades:
            bend = math.sin(self.t * 2 + ph + x * 0.05) * h * 0.3
            pygame.draw.line(surf, col, (x, y), (int(x + bend), y - h))

    def draw_ui(self, surf):
        t = self.t
        if self.message is None:
            draw_text(surf, "loves me...", small_font, IDLE_COLOR, W // 2, 14)
            draw_text(surf, "loves me not?", small_font, IDLE_COLOR, W // 2, 26)
        else:
            since = t - self.msg_time
            bounce = int(-6 * math.exp(-since * 6) * abs(math.cos(since * 14)))
            text = self.message
            if self.done:
                text = "LOVES ME!" if self.plucked % 2 == 1 else "loves me not."
            draw_text(surf, text, font, self.msg_color, W // 2, 16 + bounce)
            remaining = sum(p["alive"] for p in self.petals)
            if not self.done:
                draw_text(surf, f"{self.plucked} arraché{'s' if self.plucked > 1 else ''}",
                          small_font, (200, 200, 230), W // 2, 38)
            elif remaining == 0 and t - self.done_time > 1.0:
                draw_text(surf, "R / clic : recommencer", small_font, IDLE_COLOR, W // 2, 38)

        if not self.done and int(t * 2) % 2 == 0:
            draw_text(surf, "clic / espace", small_font, IDLE_COLOR, W // 2, H - 14)


# ---------- boucle principale ----------
def view_rect():
    sw, sh = screen.get_size()
    s = max(1, min(sw // W, sh // H))
    return s, (sw - W * s) // 2, (sh - H * s) // 2


def to_internal(pos):
    s, ox, oy = view_rect()
    return (pos[0] - ox) / s, (pos[1] - oy) / s


def main():
    global screen
    game = Game()
    while True:
        dt = min(clock.tick(60) / 1000, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.VIDEORESIZE and not pygame.version.vernum >= (2,):
                screen = pygame.display.set_mode(event.size, pygame.RESIZABLE)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                elif event.key == pygame.K_r:
                    game.reset()
                elif event.key == pygame.K_SPACE:
                    game.pluck()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                game.pluck(game.nearest_petal(to_internal(event.pos)))

        screen = pygame.display.get_surface()
        game.update(dt, to_internal(pygame.mouse.get_pos()) if pygame.mouse.get_focused() else None)
        game.draw(buf)

        s, ox, oy = view_rect()
        screen.fill((0, 0, 0))
        screen.blit(pygame.transform.scale(buf, (W * s, H * s)), (ox, oy))
        pygame.display.flip()


if __name__ == "__main__":
    main()
