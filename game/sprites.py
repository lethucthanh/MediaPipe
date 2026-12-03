import os
import pygame


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# Dinh nghia duong dan, khung kich thuoc toi da (giu dung ty le) va goc xoay (do)
SPRITE_SPECS = {
    # May bay nguoi choi, 5 loai dich thuong/tinh nhue & Boss
    "player_ship": {"path": "player/player_ship.png", "box": (78, 78), "rotate": 0},
    "scout": {"path": "enemies/scout_enemy.png", "box": (58, 58), "rotate": 180},
    "kamikaze": {"path": "enemies/kamikaze_enemy.png", "box": (60, 60), "rotate": 180},
    "shooter": {"path": "enemies/destroyer_enemy.png", "box": (66, 66), "rotate": 180},
    "destroyer": {"path": "enemies/destroyer_enemy.png", "box": (66, 66), "rotate": 180},
    "tank": {"path": "enemies/guardian_enemy.png", "box": (82, 82), "rotate": 180},
    "guardian": {"path": "enemies/guardian_enemy.png", "box": (82, 82), "rotate": 180},
    "elite": {"path": "enemies/destroyer_enemy.png", "box": (80, 80), "rotate": 180},
    "dark_emperor": {"path": "boss/dark_emperor_boss.png", "box": (275, 148), "rotate": 0},

    # Dan laser & vu khi (dan dich xoay 180 do huong xuong duoi)
    "laser_blue": {"path": "bullets/laser_blue.png", "box": (16, 38), "rotate": 0},
    "laser_blue_1": {"path": "bullets/laser_blue_frame_1.png", "box": (16, 38), "rotate": 0},
    "laser_blue_2": {"path": "bullets/laser_blue_frame_2.png", "box": (16, 38), "rotate": 0},
    "laser_blue_3": {"path": "bullets/laser_blue_frame_3.png", "box": (16, 38), "rotate": 0},
    "laser_red": {"path": "bullets/laser_red.png", "box": (16, 36), "rotate": 180},
    "laser_purple": {"path": "bullets/laser_purple.png", "box": (18, 38), "rotate": 180},
    "laser_green": {"path": "bullets/laser_green.png", "box": (18, 38), "rotate": 180},
    "plasma_bullet": {"path": "bullets/plasma_bullet.png", "box": (24, 24), "rotate": 0},
    "triple_bullet": {"path": "bullets/triple_bullet.png", "box": (36, 26), "rotate": 0},
    "boss_laser": {"path": "bullets/boss_laser.png", "box": (28, 56), "rotate": 180},
    "boss_projectile": {"path": "bullets/boss_projectile.png", "box": (30, 30), "rotate": 0},

    # Ten lua (co hoat anh lua duoi)
    "missile_large": {"path": "missiles/missile_large.png", "box": (26, 54), "rotate": 0},
    "missile_large_1": {"path": "missiles/missile_large_frame_1.png", "box": (26, 54), "rotate": 0},
    "missile_large_2": {"path": "missiles/missile_large_frame_2.png", "box": (26, 54), "rotate": 0},
    "missile_large_3": {"path": "missiles/missile_large_frame_3.png", "box": (26, 54), "rotate": 0},
    "missile_small": {"path": "missiles/missile_small.png", "box": (20, 44), "rotate": 0},

    # Bieu tuong 10 loai Buff (khop 100% bang danh sach buff)
    "buff_shield": {"path": "buffs/buff_shield.png", "box": (38, 38), "rotate": 0},
    "buff_health": {"path": "buffs/buff_health.png", "box": (38, 38), "rotate": 0},
    "buff_triple_shot": {"path": "buffs/buff_triple_shot.png", "box": (38, 38), "rotate": 0},
    "buff_speed": {"path": "buffs/buff_speed.png", "box": (38, 38), "rotate": 0},
    "buff_heal_plus": {"path": "buffs/buff_heal_plus.png", "box": (38, 38), "rotate": 0},
    "buff_damage_diamond": {"path": "buffs/buff_damage_diamond.png", "box": (38, 38), "rotate": 0},
    "buff_rocket_icon": {"path": "buffs/buff_rocket_icon.png", "box": (38, 38), "rotate": 0},
    "buff_clock": {"path": "buffs/buff_clock.png", "box": (38, 38), "rotate": 0},
    "buff_gold_coin": {"path": "buffs/buff_gold_coin.png", "box": (38, 38), "rotate": 0},
    "buff_exp_star": {"path": "buffs/buff_exp_star.png", "box": (40, 38), "rotate": 0},
    # Giu tuong thich nguoc ten cu neu can
    "buff_damage": {"path": "buffs/buff_damage.png", "box": (42, 34), "rotate": 0},
    "buff_rapid_fire": {"path": "buffs/buff_rapid_fire.png", "box": (34, 34), "rotate": 0},
    "buff_missile": {"path": "buffs/buff_missile.png", "box": (34, 34), "rotate": 0},
    "buff_exp": {"path": "buffs/buff_exp.png", "box": (40, 34), "rotate": 0},

    # Hieu ung khien, no, set, dich chuyen & Ultimate
    "shield_effect": {"path": "effects/shield_effect.png", "box": (100, 100), "rotate": 0, "alpha": 175},
    "laser_effect": {"path": "effects/laser_effect.png", "box": (72, 130), "rotate": 0},
    "missile_effect": {"path": "effects/missile_effect.png", "box": (82, 82), "rotate": 0},
    "boss_explosion": {"path": "effects/boss_explosion.png", "box": (180, 180), "rotate": 0},
    "engine_fire": {"path": "effects/engine_fire.png", "box": (14, 24), "rotate": 0},
    "lightning_effect": {"path": "effects/lightning_effect.png", "box": (36, 68), "rotate": 0},
    "energy_burst": {"path": "effects/energy_burst.png", "box": (140, 140), "rotate": 0},
    "electric_ring": {"path": "effects/electric_ring.png", "box": (120, 120), "rotate": 0},
    "vortex_1": {"path": "effects/vortex_frame_1.png", "box": (88, 88), "rotate": 0},
    "vortex_2": {"path": "effects/vortex_frame_2.png", "box": (88, 88), "rotate": 0},
    "hit_flash_blue": {"path": "effects/hit_flash_blue.png", "box": (52, 52), "rotate": 0},
}

EXPLOSION_FRAME_FILES = [
    "effects/explosion_frame_1.png",
    "effects/explosion_frame_2.png",
    "effects/explosion_frame_3.png",
    "effects/explosion_frame_4.png",
    "effects/explosion_frame_5.png",
    "effects/explosion_frame_6.png",
]


def scale_keep_aspect(surface, max_w, max_h):
    """Scale anh vua khung (max_w, max_h) nhung giu nguyen ty le goc."""
    w, h = surface.get_size()
    if w <= 0 or h <= 0:
        return surface
    ratio = min(max_w / w, max_h / h)
    new_w = max(1, int(round(w * ratio)))
    new_h = max(1, int(round(h * ratio)))
    return pygame.transform.smoothscale(surface, (new_w, new_h))


class SpriteManager:
    """Quan ly nap, xoay va tu dong dieu chinh kich thuoc toan bo PNG trong assets/."""

    def __init__(self):
        self.sprites = {}
        self.explosion_sets = {}
        self._scaled_cache = {}
        self._load_all()
        self._load_explosions()

    def _load_image(self, rel_path, box, rotate=0, alpha=None):
        full_path = os.path.join(ASSETS_DIR, rel_path)
        if not os.path.exists(full_path):
            return None
        image = pygame.image.load(full_path).convert_alpha()
        if rotate:
            image = pygame.transform.rotate(image, rotate)
        image = scale_keep_aspect(image, box[0], box[1])
        if alpha is not None:
            image = image.copy()
            image.set_alpha(alpha)
        return image

    def _load_all(self):
        for name, spec in SPRITE_SPECS.items():
            self.sprites[name] = self._load_image(
                spec["path"],
                spec["box"],
                rotate=spec.get("rotate", 0),
                alpha=spec.get("alpha"),
            )

    def _load_explosions(self):
        raw_frames = []
        for rel in EXPLOSION_FRAME_FILES:
            full_path = os.path.join(ASSETS_DIR, rel)
            if os.path.exists(full_path):
                raw_frames.append(pygame.image.load(full_path).convert_alpha())

        if not raw_frames:
            return

        size_map = {
            "small": (64, 64),
            "medium": (90, 90),
            "large": (118, 118),
            "boss": (195, 195),
        }
        for key, box in size_map.items():
            self.explosion_sets[key] = [scale_keep_aspect(f, box[0], box[1]) for f in raw_frames]

    def get(self, name):
        return self.sprites.get(name)

    def get_icon(self, name, max_size=32):
        """Lay icon da scale theo kich thuoc mong muon (co cache, giu dung ty le)."""
        key = (name, max_size)
        if key in self._scaled_cache:
            return self._scaled_cache[key]
        base = self.sprites.get(name)
        if base is None:
            return None
        spec = SPRITE_SPECS.get(name)
        # Tai lai tu anh goc de scale lon khong bi mo
        if spec is not None:
            full_path = os.path.join(ASSETS_DIR, spec["path"])
            if os.path.exists(full_path):
                raw = pygame.image.load(full_path).convert_alpha()
                scaled = scale_keep_aspect(raw, max_size, max_size)
                self._scaled_cache[key] = scaled
                return scaled
        scaled = scale_keep_aspect(base, max_size, max_size)
        self._scaled_cache[key] = scaled
        return scaled

    def get_anim_frame(self, prefix, count, ticks, interval_ms=80):
        idx = (ticks // interval_ms) % count + 1
        return self.sprites.get(f"{prefix}_{idx}") or self.sprites.get(prefix)

    def get_explosion_frames(self, size_key="medium"):
        return self.explosion_sets.get(size_key) or self.explosion_sets.get("medium") or []
