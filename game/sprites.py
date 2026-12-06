"""
Quan ly nap & cache toan bo Sprite PNG RGBA 1 lan duy nhat khi khoi dong cho
ALIEN HUNTER - ABANDONED SPACE STATION:
- Nhan vat chinh Alien Hunter (cac trang thai di chuyen, ban thuong, trung don, chet)
- 3 Quai vat 3D Sci-Fi rieng biet: Alien Grunt, Alien Runner, Alien Tank (+ 4 animation moi loai)
- 4 Nhan vat Phi hanh doan: Security Officer, Medical Officer, Engineer, Scientist
- 7 Vat pham nhiem vu: Access Card, Energy Cell, Repair Component, Data Module,
  Medical Kit, Communication Device, Navigation Chip
- 12 Tile & bieu tuong ban do tram khong gian (floor, wall, door, crate, spawn, rescue, terminal)
- Hieu ung chien dau co ban (dan plasma, no, trung don)
"""

import os
import pygame

from game.config import HEIGHT, WIDTH

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")


def resize_background_cover(surface, target_w=WIDTH, target_h=HEIGHT):
    sw, sh = surface.get_size()
    if sw <= 0 or sh <= 0 or (sw == target_w and sh == target_h):
        return surface
    scale = max(target_w / sw, target_h / sh)
    nw = max(target_w, int(round(sw * scale)))
    nh = max(target_h, int(round(sh * scale)))
    scaled = pygame.transform.scale(surface, (nw, nh))
    cx = (nw - target_w) // 2
    cy = (nh - target_h) // 2
    return scaled.subsurface(pygame.Rect(cx, cy, target_w, target_h)).copy()


def scale_keep_aspect(surface, max_w, max_h):
    w, h = surface.get_size()
    if w <= 0 or h <= 0 or (w == max_w and h == max_h):
        return surface
    ratio = min(max_w / w, max_h / h)
    new_w = max(1, int(round(w * ratio)))
    new_h = max(1, int(round(h * ratio)))
    return pygame.transform.smoothscale(surface, (new_w, new_h))


STATIC_SPRITES = {
    # Nhan vat chinh (portrait menu/story)
    "alien_hunter": ("characters/player.png", (116, 116)),
    "hud_hp": ("ui/icons/hud_hp.png", (18, 18)),

    # 3 Quai vat 3D Sci-Fi rieng biet (tach tu anh tham chieu)
    "st_alien_grunt": ("station/monsters/alien_grunt.png", (92, 92)),
    "st_alien_runner": ("station/monsters/alien_runner.png", (96, 96)),
    "st_alien_tank": ("station/monsters/alien_tank.png", (118, 118)),

    # 4 Nhan vat Phi hanh doan 3D Sci-Fi rieng biet
    "crew_security_officer": ("station/crew/security_officer.png", (92, 92)),
    "crew_medical_officer": ("station/crew/medical_officer.png", (92, 92)),
    "crew_engineer": ("station/crew/engineer.png", (92, 92)),
    "crew_scientist": ("station/crew/scientist.png", (92, 92)),

    # 7 Vat pham nhiem vu 3D Sci-Fi rieng biet
    "item_access_card": ("station/items/access_card.png", (64, 64)),
    "item_energy_cell": ("station/items/energy_cell.png", (64, 64)),
    "item_repair_component": ("station/items/repair_component.png", (64, 64)),
    "item_data_module": ("station/items/data_module.png", (64, 64)),
    "item_medical_kit": ("station/items/medical_kit.png", (64, 64)),
    "item_communication_device": ("station/items/communication_device.png", (64, 64)),
    "item_navigation_chip": ("station/items/navigation_chip.png", (64, 64)),

    # 12 Tile & bieu tuong moi truong ban do
    "env_floor_lab": ("station/env/floor_lab.png", (48, 48)),
    "env_wall_lab": ("station/env/wall_lab.png", (48, 48)),
    "env_floor_power": ("station/env/floor_power.png", (48, 48)),
    "env_wall_power": ("station/env/wall_power.png", (48, 48)),
    "env_floor_cmd": ("station/env/floor_cmd.png", (48, 48)),
    "env_wall_cmd": ("station/env/wall_cmd.png", (48, 48)),
    "env_door_locked": ("station/env/door_locked.png", (48, 48)),
    "env_door_open": ("station/env/door_open.png", (48, 48)),
    "env_obstacle_crate": ("station/env/obstacle_crate.png", (48, 48)),
    "env_spawn_pad": ("station/env/spawn_pad.png", (48, 48)),
    "env_rescue_pod": ("station/env/rescue_pod.png", (58, 58)),
    "env_terminal_console": ("station/env/terminal_console.png", (56, 56)),
}

SHEET_SEQUENCES = {
    # Nhan vat chinh Alien Hunter (di chuyen, ban thuong, trung don, chet)
    "player_idle": ("player/idle/player_idle.png", 6, (66, 66)),
    "player_move_left": ("player/move/player_move_left.png", 6, (66, 66)),
    "player_move_right": ("player/move/player_move_right.png", 6, (66, 66)),
    "player_move_up": ("player/move/player_move_up.png", 6, (66, 66)),
    "player_move_down": ("player/move/player_move_down.png", 6, (66, 66)),
    "player_move_diagonal": ("player/move/player_move_diagonal.png", 6, (66, 66)),
    "player_shoot": ("player/shoot/player_shoot.png", 8, (66, 66)),
    "player_hit": ("player/hit/player_hit.png", 4, (66, 66)),
    "player_death": ("player/death/player_death.png", 10, (66, 66)),

    # 3 Quai vat 3D Sci-Fi x 4 hoat anh rieng biet (move, attack, hit, death)
    "st_alien_grunt_move": ("station/monsters/alien_grunt/alien_grunt_move.png", 6, (64, 64)),
    "st_alien_grunt_attack": ("station/monsters/alien_grunt/alien_grunt_attack.png", 6, (64, 64)),
    "st_alien_grunt_hit": ("station/monsters/alien_grunt/alien_grunt_hit.png", 4, (64, 64)),
    "st_alien_grunt_death": ("station/monsters/alien_grunt/alien_grunt_death.png", 6, (64, 64)),

    "st_alien_runner_move": ("station/monsters/alien_runner/alien_runner_move.png", 6, (68, 68)),
    "st_alien_runner_attack": ("station/monsters/alien_runner/alien_runner_attack.png", 6, (68, 68)),
    "st_alien_runner_hit": ("station/monsters/alien_runner/alien_runner_hit.png", 4, (68, 68)),
    "st_alien_runner_death": ("station/monsters/alien_runner/alien_runner_death.png", 6, (68, 68)),

    "st_alien_tank_move": ("station/monsters/alien_tank/alien_tank_move.png", 6, (88, 88)),
    "st_alien_tank_attack": ("station/monsters/alien_tank/alien_tank_attack.png", 6, (88, 88)),
    "st_alien_tank_hit": ("station/monsters/alien_tank/alien_tank_hit.png", 4, (88, 88)),
    "st_alien_tank_death": ("station/monsters/alien_tank/alien_tank_death.png", 6, (88, 88)),

    # Hieu ung ban thuong & chien dau co ban
    "plasma_shot_fx": ("skills/plasma_shot/plasma_shot.png", 8, (34, 34)),
    "fx_hit": ("effects/hit/hit.png", 6, (56, 56)),
    "fx_explosion": ("effects/explosion/explosion.png", 10, (86, 86)),
}


class SpriteManager:
    """Nap & cache 1 lan toan bo anh PNG RGBA, khong bao gio load anh trong vong lap game."""

    def __init__(self):
        self.images = {}
        self.anim_frames = {}
        self.icon_cache = {}
        self.backgrounds = {}
        self.missing_assets = []
        self._load_all()

    def _safe_load(self, rel_path):
        full = os.path.join(ASSETS_DIR, rel_path)
        if not os.path.exists(full):
            self.missing_assets.append(rel_path)
            return None
        try:
            return pygame.image.load(full).convert_alpha()
        except Exception:
            self.missing_assets.append(rel_path)
            return None

    def _slice_sheet(self, sheet, count, target_box):
        sw, sh = sheet.get_size()
        fw = max(1, sw // max(1, count))
        frames = []
        for i in range(count):
            rect = pygame.Rect(i * fw, 0, min(fw, sw - i * fw), sh)
            if rect.width <= 0:
                break
            sub = sheet.subsurface(rect).copy()
            frames.append(scale_keep_aspect(sub, target_box[0], target_box[1]))
        return frames

    def _load_all(self):
        for key, (rel_path, size) in STATIC_SPRITES.items():
            surf = self._safe_load(rel_path)
            if surf is not None:
                if key.startswith("env_floor_") or key.startswith("env_wall_") or key in ("env_door_locked", "env_door_open", "env_obstacle_crate", "env_spawn_pad"):
                    self.images[key] = pygame.transform.smoothscale(surf, size)
                else:
                    self.images[key] = scale_keep_aspect(surf, size[0], size[1])

        for key, (rel_path, count, box) in SHEET_SEQUENCES.items():
            sheet = self._safe_load(rel_path)
            if sheet is not None:
                self.anim_frames[key] = self._slice_sheet(sheet, count, box)

        # Anh nen menu / cot truyen (KHONG dung lam nen gameplay ban do!)
        for bg_key, rel in (
            ("bg_home", "backgrounds/stage_1_background.png"),
            ("bg_map1", "backgrounds/stage_1_background.png"),
            ("bg_map2", "backgrounds/stage_2_background.png"),
            ("bg_map3", "backgrounds/stage_3_background.png"),
        ):
            surf = self._safe_load(rel)
            if surf is not None:
                self.backgrounds[bg_key] = resize_background_cover(surf, WIDTH, HEIGHT)

    def get(self, key):
        return self.images.get(key)

    def get_icon(self, key, max_size=36):
        ck = (key, max_size)
        if ck in self.icon_cache:
            return self.icon_cache[ck]
        src = self.images.get(key)
        if src is None:
            return None
        scaled = scale_keep_aspect(src, max_size, max_size)
        self.icon_cache[ck] = scaled
        return scaled

    def get_anim_frames(self, key):
        return self.anim_frames.get(key, [])

    def get_background(self, key):
        return self.backgrounds.get(key) or self.backgrounds.get("bg_home")

    def get_player_animation_map(self):
        idle = self.anim_frames.get("player_idle", [])
        return {
            "idle": idle,
            "move_left": self.anim_frames.get("player_move_left", idle),
            "move_right": self.anim_frames.get("player_move_right", idle),
            "move_up": self.anim_frames.get("player_move_up", idle),
            "move_down": self.anim_frames.get("player_move_down", idle),
            "move_diagonal": self.anim_frames.get("player_move_diagonal", idle),
            "shoot": self.anim_frames.get("player_shoot", idle),
            "hit": self.anim_frames.get("player_hit", idle),
            "death": self.anim_frames.get("player_death", idle),
        }
