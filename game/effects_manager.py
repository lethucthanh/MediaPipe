"""
Quan ly hieu ung chien dau Sci-Fi cho ALIEN HUNTER - ABANDONED SPACE STATION:
- Muzzle Flash tai dau sung (anh sang loe xanh cyan/trang + tia lua dinh huong)
- Va cham nang luong + tia dien nho khi trung quai (KHONG hieu ung mau / bao luc)
- Hieu ung bien mat nhe khi dan cham tuong hoac het tam bay
- Hieu ung tan bien nang luong + hoat anh bien mat rieng khi tieu diet 3 loai quai
"""

import math
import random
import pygame

from game.config import BLUE, CYAN, WHITE


class EffectManager:
    MAX_EFFECTS = 48
    MAX_EFFECTS_LOW_FX = 18

    def __init__(self):
        self.effects = []          # Sprite-sheet animations (st_alien_*_death, fx_hit...)
        self.muzzle_flashes = []   # Loe sang dau sung Plasma
        self.plasma_impacts = []   # Va cham nang luong + tia dien nho khi trung muc tieu
        self.plasma_fades = []     # Hieu ung tan bien khi dan het tam / cham tuong
        self.dissolve_rings = []   # Vong nang luong tan bien khi quai bi tieu diet
        self.low_fx_mode = False
        self._glow_cache = {}

    def _get_glow_surf(self, radius, color, alpha):
        key = (int(radius), color, int(alpha))
        surf = self._glow_cache.get(key)
        if surf is not None:
            return surf
        r = max(2, int(radius))
        s = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
        c = (r + 2, r + 2)
        pygame.draw.circle(s, (*color, max(0, min(255, int(alpha // 2)))), c, r)
        pygame.draw.circle(s, (*color, max(0, min(255, int(alpha)))), c, max(2, int(r * 0.58)))
        if len(self._glow_cache) > 96:
            self._glow_cache.clear()
        self._glow_cache[key] = s
        return s

    def clear(self):
        self.effects.clear()
        self.muzzle_flashes.clear()
        self.plasma_impacts.clear()
        self.plasma_fades.clear()
        self.dissolve_rings.clear()

    def spawn(self, anim_key, x, y, fps=14.0):
        cap = self.MAX_EFFECTS_LOW_FX if self.low_fx_mode else self.MAX_EFFECTS
        if len(self.effects) >= cap:
            self.effects.pop(0)
        self.effects.append(
            {
                "anim_key": anim_key,
                "x": float(x),
                "y": float(y),
                "fps": float(fps),
                "elapsed_ms": 0.0,
                "frame_idx": 0,
            }
        )

    def spawn_muzzle_flash(self, x, y, angle_rad):
        """Anh sang loe dau sung Plasma + tia sang nhe (ton tai ~95ms)."""
        if len(self.muzzle_flashes) >= 8:
            self.muzzle_flashes.pop(0)
        self.muzzle_flashes.append(
            {
                "x": float(x),
                "y": float(y),
                "angle": float(angle_rad),
                "elapsed_ms": 0.0,
                "duration_ms": 95.0,
            }
        )

    def spawn_plasma_impact(self, x, y, color=CYAN):
        """Hieu ung va cham nang luong + 5 tia dien nho khi trung quai (khong mau me)."""
        if len(self.plasma_impacts) >= (10 if self.low_fx_mode else 24):
            self.plasma_impacts.pop(0)
        bolts = []
        bolt_count = 3 if self.low_fx_mode else 5
        for _ in range(bolt_count):
            ang = random.uniform(0, math.tau)
            length = random.uniform(14.0, 26.0)
            mid_ang = ang + random.uniform(-0.45, 0.45)
            mid_len = length * 0.52
            bolts.append(
                (
                    (math.cos(mid_ang) * mid_len, math.sin(mid_ang) * mid_len),
                    (math.cos(ang) * length, math.sin(ang) * length),
                )
            )
        self.plasma_impacts.append(
            {
                "x": float(x),
                "y": float(y),
                "color": color,
                "bolts": bolts,
                "elapsed_ms": 0.0,
                "duration_ms": 210.0,
            }
        )

    def spawn_plasma_fade(self, x, y, color=CYAN):
        """Hieu ung bien mat nhe khi dan Plasma het tam bay hoac cham tuong."""
        if len(self.plasma_fades) >= 18:
            self.plasma_fades.pop(0)
        self.plasma_fades.append(
            {
                "x": float(x),
                "y": float(y),
                "color": color,
                "elapsed_ms": 0.0,
                "duration_ms": 175.0,
            }
        )

    def spawn_energy_dissolve(self, x, y, color=CYAN):
        """Hieu ung tan bien nang luong Sci-Fi khi quai het HP (khong mau)."""
        if len(self.dissolve_rings) >= 14:
            self.dissolve_rings.pop(0)
        sparks = []
        for _ in range(5 if self.low_fx_mode else 10):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(1.0, 3.2)
            sparks.append([float(x), float(y), math.cos(ang) * spd, math.sin(ang) * spd - 0.6])
        self.dissolve_rings.append(
            {
                "x": float(x),
                "y": float(y),
                "color": color,
                "sparks": sparks,
                "elapsed_ms": 0.0,
                "duration_ms": 380.0,
            }
        )

    def update(self, dt_ms, sprites=None):
        if dt_ms <= 0:
            return
        for fx in self.effects[:]:
            frames = sprites.get_anim_frames(fx["anim_key"]) if sprites is not None else []
            n = max(1, len(frames))
            step_ms = 1000.0 / max(1.0, fx["fps"])
            fx["elapsed_ms"] += dt_ms
            idx = int(fx["elapsed_ms"] // step_ms)
            if idx >= n:
                self.effects.remove(fx)
            else:
                fx["frame_idx"] = idx

        for mf in self.muzzle_flashes[:]:
            mf["elapsed_ms"] += dt_ms
            if mf["elapsed_ms"] >= mf["duration_ms"]:
                self.muzzle_flashes.remove(mf)

        for imp in self.plasma_impacts[:]:
            imp["elapsed_ms"] += dt_ms
            if imp["elapsed_ms"] >= imp["duration_ms"]:
                self.plasma_impacts.remove(imp)

        for fd in self.plasma_fades[:]:
            fd["elapsed_ms"] += dt_ms
            if fd["elapsed_ms"] >= fd["duration_ms"]:
                self.plasma_fades.remove(fd)

        for dr in self.dissolve_rings[:]:
            dr["elapsed_ms"] += dt_ms
            for sp in dr["sparks"]:
                sp[0] += sp[2]
                sp[1] += sp[3]
            if dr["elapsed_ms"] >= dr["duration_ms"]:
                self.dissolve_rings.remove(dr)

    def draw(self, screen, sprites, cam_x, cam_y):
        # 1. Sprite-sheet animations (quai tan bien, hit)
        for fx in self.effects:
            frames = sprites.get_anim_frames(fx["anim_key"])
            if frames and fx["frame_idx"] < len(frames):
                img = frames[fx["frame_idx"]]
                sx = int(fx["x"] - cam_x)
                sy = int(fx["y"] - cam_y)
                screen.blit(img, img.get_rect(center=(sx, sy)))

        # 2. Muzzle Flash tai dau sung (quang sang xanh + loi trang + tia huong ban)
        for mf in self.muzzle_flashes:
            ratio = max(0.0, 1.0 - mf["elapsed_ms"] / mf["duration_ms"])
            sx = int(mf["x"] - cam_x)
            sy = int(mf["y"] - cam_y)
            ang = mf["angle"]
            glow_r = max(6, int(20 * ratio))
            glow = self._get_glow_surf(glow_r, CYAN, int(140 * ratio))
            screen.blit(glow, glow.get_rect(center=(sx, sy)))
            tip_len = int(18 * ratio) + 4
            tx = sx + int(math.cos(ang) * tip_len)
            ty = sy + int(math.sin(ang) * tip_len)
            pygame.draw.line(screen, CYAN, (sx, sy), (tx, ty), max(2, int(5 * ratio)))
            pygame.draw.circle(screen, WHITE, (sx, sy), max(2, int(7 * ratio)))

        # 3. Va cham nang luong + tia dien nho khi trung quai
        for imp in self.plasma_impacts:
            prog = imp["elapsed_ms"] / imp["duration_ms"]
            inv = max(0.0, 1.0 - prog)
            sx = int(imp["x"] - cam_x)
            sy = int(imp["y"] - cam_y)
            col = imp["color"]
            ring_r = int(7 + prog * 22)
            glow = self._get_glow_surf(max(6, int(18 * inv)), col, int(150 * inv))
            screen.blit(glow, glow.get_rect(center=(sx, sy)))
            pygame.draw.circle(screen, col, (sx, sy), ring_r, 2)
            if inv > 0.35:
                pygame.draw.circle(screen, WHITE, (sx, sy), max(2, int(7 * inv)))
            # Tia dien nho (ziczac 2 doan)
            for (mx, my), (ex, ey) in imp["bolts"]:
                p_mid = (sx + int(mx * (0.6 + 0.5 * prog)), sy + int(my * (0.6 + 0.5 * prog)))
                p_end = (sx + int(ex * (0.6 + 0.5 * prog)), sy + int(ey * (0.6 + 0.5 * prog)))
                pygame.draw.lines(screen, WHITE if inv > 0.5 else col, False, [(sx, sy), p_mid, p_end], 2)

        # 4. Hieu ung tan bien khi dan het tam bay / cham tuong
        for fd in self.plasma_fades:
            prog = fd["elapsed_ms"] / fd["duration_ms"]
            inv = max(0.0, 1.0 - prog)
            sx = int(fd["x"] - cam_x)
            sy = int(fd["y"] - cam_y)
            r = max(2, int(10 * (1.0 - prog * 0.5) + prog * 6))
            glow = self._get_glow_surf(max(4, int(12 * inv)), fd["color"], int(115 * inv))
            screen.blit(glow, glow.get_rect(center=(sx, sy)))
            pygame.draw.circle(screen, fd["color"], (sx, sy), r, 1)

        # 5. Vong tan bien nang luong khi tieu diet quai
        for dr in self.dissolve_rings:
            prog = dr["elapsed_ms"] / dr["duration_ms"]
            inv = max(0.0, 1.0 - prog)
            sx = int(dr["x"] - cam_x)
            sy = int(dr["y"] - cam_y)
            col = dr["color"]
            rad = int(12 + prog * 36)
            pygame.draw.circle(screen, col, (sx, sy), rad, 2)
            pygame.draw.circle(screen, CYAN, (sx, sy), max(4, int(rad * 0.65)), 1)
            for sp in dr["sparks"]:
                psx, psy = int(sp[0] - cam_x), int(sp[1] - cam_y)
                sz = max(2, int(4 * inv))
                pygame.draw.circle(screen, WHITE if inv > 0.55 else col, (psx, psy), sz)
