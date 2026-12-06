"""
Trang thai chinh cua game ALIEN HUNTER - ABANDONED SPACE STATION:
- Quan ly 3 ban do tram khong gian (Research Lab, Power Control, Command Center)
- Quan ly chien dau co ban (HP nguoi choi, danh thuong, 3 loai quai vat rieng biet)
- Quan ly 7 vat pham nhiem vu & AI Scanner (xac nhan thu thap, chong cong vo han)
- Quan ly 4 phi hanh doan giai cuu & dong doi ho tro co chuc nang thuc te
- Kiem tra dieu kien hoan thanh nhiem vu nghiem ngat (MISSION COMPLETED)
(DA XOA HOAN TOAN: Ky nang, Buff, EXP, Level, Boss).
"""

import math
import random
import pygame

from game.animation import AnimationController
from game.bullet_manager import BulletManager
from game.config import (
    CYAN,
    EASY_MODE_CONFIG,
    GOLD,
    GREEN,
    HEIGHT,
    MAX_PARTICLES,
    MAX_PARTICLES_LOW_FX,
    NORMAL_FIRE_DELAY_MS,
    NORMAL_SHOT_DAMAGE,
    ORANGE,
    PLAY_VIEWPORT,
    PLAYER_MAX_HP,
    PLAYER_MOVE_SPEED,
    PURPLE,
    RED,
    WHITE,
    WIDTH,
    WEBCAM_CORNER_ORDER,
    WEBCAM_POSITIONS,
    WEBCAM_SIZE,
    YELLOW,
)
from game.effects_manager import EffectManager
from game.items_data import CREW_ORDER, CREW_SPECS, MISSION_ITEM_ORDER, MISSION_ITEMS, MONSTER_SPECS
from game.save_system import load_progress, save_progress
from game.station_maps import StationMap, WORLD_H, WORLD_W
from game.story_data import STORY_CHAPTERS


class GameState:
    def __init__(self, load_save=True, audio=None):
        self.audio = audio
        self.effects = EffectManager()
        self.bullet_mgr = BulletManager()
        self.sprites_ref = None
        self.player_anim = None

        self.game_state = "home"
        self.selected_map = 1
        self.unlocked_map = 1
        self.completed_maps = set()
        self.low_fx_mode = False

        # Tien trinh lau dai: phi hanh doan da giai cuu & kho vat pham
        self.rescued_crew = set()
        self.inventory = {k: 0 for k in MISSION_ITEM_ORDER}
        self.total_kills = 0
        self.total_scanned_items = 0

        # Ban do hien tai & Camera theo doi nguoi choi
        self.station_map = None
        self.cam_x = 0.0
        self.cam_y = 0.0

        # Nhan vat chinh (CHI HP & danh thuong)
        self.player = pygame.Rect(0, 0, 36, 36)
        self.player_hp = PLAYER_MAX_HP
        self.player_max_hp = PLAYER_MAX_HP
        self.player_facing = (0.0, -1.0)
        self.player_dead_timer_ms = 0
        self.player_invuln_ms = 0
        self.last_fire_time = 0
        self.keyboard_shoot = False
        self.auto_attack_firing = False

        # Trang thai man choi hien tai
        self.enemies = []
        self.pending_monster_spawns = []  # Quai cho vao dot sau (co thoi gian nghi, tranh ap dao)
        self.last_monster_spawn_ms = 0
        self._map_entry_rescued_crew = set()
        self.bullets = []
        self.enemy_bullets = []
        self.world_items = []
        self.allies = []
        self.particles = []
        self.floating_texts = []
        self.map_kills_by_type = {"alien_grunt": 0, "alien_runner": 0, "alien_tank": 0}
        self.map_items_collected = {k: 0 for k in MISSION_ITEM_ORDER}
        self.map_rescued_crew = set()
        self.map_completed_repairs = set()

        # Trang thai ho tro cua Medical Officer trong man hien tai (theo EASY_MODE_CONFIG)
        self.medic_heals_left = EASY_MODE_CONFIG["medic_ally_max_heals"]
        self.medic_cooldown_ms = 0

        # Trang thai AI Scanner
        self.scanner_open = False
        self.scanner_summary = {}
        self.scanner_feedback = ""
        self.scanner_feedback_color = CYAN
        self.scanner_feedback_timer = 0

        # Trang thai tuong tac & thong bao HUD
        self.nearby_prompt = ""
        self.banner_text = ""
        self.banner_color = CYAN
        self.banner_timer = 0
        self.left_hand_status = "CHƯA THẤY TAY TRÁI (WASD)"
        self.right_hand_status = "NGỪNG BẮN (KHÔNG THẤY TAY PHẢI)"
        self.webcam_corner = "play_bottom_right"
        self.last_play_tick = 0

        # Trang thai cot truyen & ho so huong dan
        self.has_seen_intro_story = False
        self.story_chapter = "prologue"
        self.story_slide_idx = 0
        self.story_char_count = 0.0
        self.story_next_action = ("state", "home")
        self.story_last_tick = 0
        self.info_scroll_y = 0
        self.info_max_scroll = 0
        self.stars = self._create_stars()

        if load_save:
            load_progress(self)
        if load_save and not self.has_seen_intro_story:
            self.open_story("prologue", ("state", "home"))

    def attach_sprites(self, sprites):
        self.sprites_ref = sprites
        self.player_anim = AnimationController(
            sprites.get_player_animation_map(),
            default_state="idle",
            fps_map={
                "idle": 8,
                "move_left": 12,
                "move_right": 12,
                "move_up": 12,
                "move_down": 12,
                "move_diagonal": 12,
                "shoot": 16,
                "hit": 14,
                "death": 8,
            },
            one_shot_states=("shoot", "hit", "death"),
        )

    def play_sfx(self, name, min_gap_ms=50):
        if self.audio is not None:
            self.audio.play_sfx(name, min_gap_ms=min_gap_ms)

    def sync_bgm(self):
        if self.audio is None:
            return
        if self.game_state in ("playing", "paused") and self.station_map is not None:
            self.audio.play_bgm(self.station_map.bgm_key)
        else:
            self.audio.play_bgm("stage1")

    def save_now(self):
        return save_progress(self)

    def toggle_low_fx(self):
        self.low_fx_mode = not self.low_fx_mode
        self.effects.low_fx_mode = self.low_fx_mode
        self.save_now()
        return self.low_fx_mode

    def cycle_webcam_corner(self):
        idx = WEBCAM_CORNER_ORDER.index(self.webcam_corner)
        self.webcam_corner = WEBCAM_CORNER_ORDER[(idx + 1) % len(WEBCAM_CORNER_ORDER)]

    def get_webcam_rect(self):
        pos = WEBCAM_POSITIONS.get(self.webcam_corner)
        return None if pos is None else pygame.Rect(pos[0], pos[1], WEBCAM_SIZE[0], WEBCAM_SIZE[1])

    @staticmethod
    def _create_stars(count=70):
        return [[random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(1, 2)] for _ in range(count)]

    def update_stars(self):
        for s in self.stars:
            s[1] += s[2]
            if s[1] > HEIGHT:
                s[1] = 0
                s[0] = random.randint(0, WIDTH)

    def show_banner(self, text, color=CYAN, frames=105):
        self.banner_text = str(text)
        self.banner_color = color
        self.banner_timer = frames

    def set_scanner_feedback(self, text, color=CYAN, frames=120):
        self.scanner_feedback = str(text)
        self.scanner_feedback_color = color
        self.scanner_feedback_timer = frames

    def add_floating_text(self, wx, wy, text, color=YELLOW):
        self.floating_texts.append({"x": float(wx), "y": float(wy), "text": str(text), "color": color, "life": 50})

    def add_particles(self, wx, wy, color=CYAN, count=6):
        cap = MAX_PARTICLES_LOW_FX if self.low_fx_mode else MAX_PARTICLES
        n = 2 if self.low_fx_mode else count
        for _ in range(n):
            if len(self.particles) >= cap:
                break
            self.particles.append(
                {
                    "x": float(wx),
                    "y": float(wy),
                    "vx": random.uniform(-3.0, 3.0),
                    "vy": random.uniform(-3.0, 3.0),
                    "life": random.randint(12, 24),
                    "color": color,
                    "size": random.randint(2, 4),
                }
            )

    def update_particles(self):
        for p in self.particles[:]:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["life"] -= 1
            if p["life"] <= 0:
                self.particles.remove(p)
        for ft in self.floating_texts[:]:
            ft["y"] -= 0.85
            ft["life"] -= 1
            if ft["life"] <= 0:
                self.floating_texts.remove(ft)
        if self.banner_timer > 0:
            self.banner_timer -= 1
        if self.scanner_feedback_timer > 0:
            self.scanner_feedback_timer -= 1

    # -------------------- KHOI TAO MAN CHOI & BAN DO --------------------
    def begin_map_with_story(self, map_id):
        map_id = max(1, min(3, int(map_id)))
        self.selected_map = map_id
        ch = f"map_{map_id}_intro"
        if ch in STORY_CHAPTERS:
            self.open_story(ch, ("start_map", map_id))
        else:
            self.start_map(map_id)

    def start_map(self, map_id):
        map_id = max(1, min(3, int(map_id)))
        self.selected_map = map_id
        self.station_map = StationMap(map_id)

        self.player.center = self.station_map.spawn
        self.player_hp = self.player_max_hp
        self.player_facing = (0.0, -1.0)
        self.player_dead_timer_ms = 0
        self.player_invuln_ms = 600
        self.last_fire_time = 0
        self.keyboard_shoot = False
        self.auto_attack_firing = False

        if self.player_anim is not None:
            self.player_anim.set_state("idle", force_restart=True)
            self.player_anim.locked_one_shot = False

        self.bullets.clear()
        self.enemy_bullets.clear()
        self.particles.clear()
        self.floating_texts.clear()
        self.effects.clear()

        self.map_kills_by_type = {"alien_grunt": 0, "alien_runner": 0, "alien_tank": 0}
        self.map_items_collected = {k: 0 for k in MISSION_ITEM_ORDER}
        self.map_rescued_crew = set()
        self.map_completed_repairs = set()

        self.medic_heals_left = EASY_MODE_CONFIG["medic_ally_max_heals"]
        self.medic_cooldown_ms = 0
        self.scanner_open = False
        self.scanner_feedback = ""
        self.nearby_prompt = ""
        self._map_entry_rescued_crew = set(self.rescued_crew)

        # Sinh quai vat theo dot co gioi han so quai cung luc & khoang cach an toan (EASY MODE)
        self.enemies = []
        self.pending_monster_spawns = []
        now = pygame.time.get_ticks()
        self.last_monster_spawn_ms = now
        max_active = EASY_MODE_CONFIG["max_active_monsters"].get(map_id, 3)
        min_dist = EASY_MODE_CONFIG["monster_min_spawn_dist"]
        px, py = self.player.center

        # Sap xep uu tien sinh truoc cac quai cach xa nguoi choi
        ordered = sorted(
            list(enumerate(self.station_map.initial_monsters)),
            key=lambda item: -math.hypot(item[1][1][0] - px, item[1][1][1] - py),
        )
        for idx, (mtype, (mx, my)) in ordered:
            if len(self.enemies) < max_active and math.hypot(mx - px, my - py) >= min_dist:
                self._spawn_enemy_instance(idx, mtype, mx, my, now)
            else:
                self.pending_monster_spawns.append((idx, mtype, mx, my))

        # Dat vat pham nhiem vu tai toa do cac phong
        self.world_items = []
        for it in self.station_map.initial_items:
            ix, iy = it["pos"]
            self.world_items.append(
                {
                    "uid": it["id"],
                    "item_id": it["item_id"],
                    "rect": pygame.Rect(ix - 20, iy - 20, 40, 40),
                    "room": it["room"],
                    "collected": False,
                }
            )

        # Khoi tao cac dong doi phi hanh doan da giai cuu tu man truoc
        self.allies = []
        self._sync_active_allies()

        self.update_camera(instant=True)
        self.last_play_tick = now
        self.game_state = "playing"
        self.show_banner(
            f"{self.station_map.code}: {self.station_map.name} — EASY MODE",
            CYAN,
            frames=135,
        )
        self.sync_bgm()

    def _spawn_enemy_instance(self, idx, mtype, mx, my, now):
        spec = MONSTER_SPECS[mtype]
        rw, rh = spec["rect_size"]
        self.enemies.append(
            {
                "id": f"e_{idx}",
                "type": mtype,
                "name": spec["name"],
                "rect": pygame.Rect(mx - rw // 2, my - rh // 2, rw, rh),
                "home": (mx, my),
                "hp": float(spec["hp"]),
                "max_hp": float(spec["hp"]),
                "speed": float(spec["speed"]),
                "damage": int(spec["damage"]),
                "attack_range": float(spec["attack_range"]),
                "aggro_range": float(spec["aggro_range"]),
                "attack_cooldown_ms": int(spec["attack_cooldown_ms"]),
                "last_attack_ms": now,
                "can_shoot": bool(spec.get("can_shoot", False)),
                "shot_interval_ms": int(spec.get("shot_interval_ms", 2200)),
                "last_shot_ms": now + random.randint(600, 1400),
                "bullet_speed": float(spec.get("bullet_speed", 4.5)),
                "bullet_damage": int(spec.get("bullet_damage", 9)),
                "color": spec["color"],
                "anim_ms": random.randint(0, 600),
                "attack_anim_ms": 0,
                "hit_flash_ms": 0,
                "white_flash_ms": 0,
                "patrol_angle": random.uniform(0, math.tau),
            }
        )

    def update_monster_spawns(self, now):
        """Sinh dan quai con lai sau khoang nghi, giu gioi han so quai cung luc va tranh sat nguoi choi."""
        if not self.pending_monster_spawns or self.station_map is None:
            return
        max_active = EASY_MODE_CONFIG["max_active_monsters"].get(self.station_map.id, 3)
        rest_ms = EASY_MODE_CONFIG["monster_spawn_rest_ms"]
        min_dist = EASY_MODE_CONFIG["monster_min_spawn_dist"]
        if len(self.enemies) >= max_active or (now - self.last_monster_spawn_ms < rest_ms):
            return
        px, py = self.player.center
        for i, (idx, mtype, mx, my) in enumerate(self.pending_monster_spawns):
            if math.hypot(mx - px, my - py) >= min_dist:
                self.pending_monster_spawns.pop(i)
                self._spawn_enemy_instance(idx, mtype, mx, my, now)
                self.last_monster_spawn_ms = now
                return
        # Neu moi diem con lai deu gan -> chon diem xa nhat de khong bao gio ket nhiem vu
        far_i = max(range(len(self.pending_monster_spawns)), key=lambda i: math.hypot(self.pending_monster_spawns[i][2] - px, self.pending_monster_spawns[i][3] - py))
        idx, mtype, mx, my = self.pending_monster_spawns.pop(far_i)
        self._spawn_enemy_instance(idx, mtype, mx, my, now)
        self.last_monster_spawn_ms = now

    def retry_current_map(self):
        """Choi lai man hien tai tu trang thai ban dau, KHONG xoa tien trinh cac man truoc do."""
        self.rescued_crew = set(self._map_entry_rescued_crew)
        self.start_map(self.selected_map)
        self.show_banner(f"CHƠI LẠI {self.station_map.code} — FULL {self.player_max_hp} HP!", CYAN, frames=110)

    def _sync_active_allies(self):
        """Dong bo danh sach dong doi thuc te di theo nguoi choi tu self.rescued_crew."""
        existing = {a["crew_id"] for a in self.allies}
        offsets = [(-44, 34), (44, 34), (-44, -34), (44, -34)]
        for i, crew_id in enumerate(CREW_ORDER):
            if crew_id in self.rescued_crew and crew_id not in existing:
                ox, oy = offsets[i % len(offsets)]
                ax = max(64, min(WORLD_W - 64, self.player.centerx + ox))
                ay = max(64, min(WORLD_H - 64, self.player.centery + oy))
                self.allies.append(
                    {
                        "crew_id": crew_id,
                        "rect": pygame.Rect(ax - 17, ay - 17, 34, 34),
                        "last_action_ms": 0,
                        "offset": (ox, oy),
                    }
                )

    def update_camera(self, instant=False):
        view_w = PLAY_VIEWPORT.width
        view_h = PLAY_VIEWPORT.height
        target_x = max(0.0, min(float(max(0, WORLD_W - view_w)), self.player.centerx - view_w * 0.5))
        target_y = max(0.0, min(float(max(0, WORLD_H - view_h)), self.player.centery - view_h * 0.5))
        if instant:
            self.cam_x = target_x
            self.cam_y = target_y
        else:
            self.cam_x += (target_x - self.cam_x) * 0.22
            self.cam_y += (target_y - self.cam_y) * 0.22

    def set_player_move_anim(self, dx, dy):
        if self.player_anim is None:
            return
        if dx != 0 and dy != 0:
            self.player_anim.set_state("move_diagonal")
        elif dx < 0:
            self.player_anim.set_state("move_left")
        elif dx > 0:
            self.player_anim.set_state("move_right")
        elif dy < 0:
            self.player_anim.set_state("move_up")
        elif dy > 0:
            self.player_anim.set_state("move_down")
        else:
            self.player_anim.set_state("idle")

    # -------------------- CHIEN DAU CO BAN & SAT THUONG --------------------
    def damage_player(self, amount):
        if self.player_invuln_ms > 0 or self.player_dead_timer_ms > 0:
            return False
        self.player_hp = max(0, self.player_hp - int(amount))
        self.player_invuln_ms = EASY_MODE_CONFIG["player_invuln_ms"]
        self.effects.spawn("fx_hit", self.player.centerx, self.player.centery, fps=16)
        self.add_floating_text(self.player.centerx, self.player.top - 10, f"-{int(amount)} HP", RED)
        self.play_sfx("alien_attack", min_gap_ms=150)
        if self.player_hp <= 0:
            if self.player_anim is not None:
                self.player_anim.play_once("death")
            self.player_dead_timer_ms = 750
        else:
            if self.player_anim is not None:
                self.player_anim.play_once("hit")
        return True

    def heal_player(self, amount, label=None):
        if self.player_hp >= self.player_max_hp:
            return False
        before = self.player_hp
        self.player_hp = min(self.player_max_hp, self.player_hp + int(amount))
        healed = self.player_hp - before
        if healed > 0:
            self.add_floating_text(self.player.centerx, self.player.top - 16, label or f"+{healed} HP", GREEN)
            self.play_sfx("recovery", min_gap_ms=140)
            return True
        return False

    def use_medical_kit(self):
        if self.inventory.get("medical_kit", 0) <= 0:
            self.show_banner("KHÔNG CÓ MEDICAL KIT TRONG KHO ĐỒ!", ORANGE, frames=75)
            return False
        if self.player_hp >= self.player_max_hp:
            self.show_banner(f"MÁU ĐÃ ĐẦY ({self.player_max_hp}/{self.player_max_hp} HP)!", GREEN, frames=60)
            return False
        heal_amt = EASY_MODE_CONFIG["medkit_heal_hp"]
        self.inventory["medical_kit"] -= 1
        self.heal_player(heal_amt, label=f"MEDICAL KIT +{heal_amt} HP!")
        self.show_banner(f"ĐÃ DÙNG MEDICAL KIT (+{heal_amt} HP)!", GREEN, frames=80)
        self.save_now()
        return True

    def destroy_enemy(self, enemy):
        if enemy not in self.enemies:
            return
        ex, ey = enemy["rect"].center
        mtype = enemy["type"]
        self.enemies.remove(enemy)
        self.effects.spawn(f"st_{mtype}_death", ex, ey, fps=12)
        self.effects.spawn_energy_dissolve(ex, ey, color=enemy["color"])
        self.add_particles(ex, ey, CYAN, count=7)
        self.play_sfx("alien_death", min_gap_ms=70)
        self.map_kills_by_type[mtype] = self.map_kills_by_type.get(mtype, 0) + 1
        self.total_kills += 1
        self.last_monster_spawn_ms = pygame.time.get_ticks()

    # -------------------- THU THAP VAT PHAM & GIAI CUU --------------------
    def add_mission_item(self, item_id, source="station"):
        if item_id not in MISSION_ITEMS:
            return False
        self.inventory[item_id] = self.inventory.get(item_id, 0) + 1
        self.map_items_collected[item_id] = self.map_items_collected.get(item_id, 0) + 1
        if source == "scanner":
            self.total_scanned_items += 1
        spec = MISSION_ITEMS[item_id]
        self.add_floating_text(self.player.centerx, self.player.top - 18, f"+1 {spec['name']}", spec["color"])
        self.show_banner(f"THU THẬP: {spec['name']} ({spec['vn_name']})", spec["color"], frames=95)
        self.play_sfx("item_pickup", min_gap_ms=80)
        self.save_now()
        return True

    def get_item_progress_count(self, item_id):
        """So luong vat pham hien co de dap ung nhiem vu (tinh ca vat pham thu trong man hoac dang giu trong kho)."""
        return max(self.map_items_collected.get(item_id, 0), self.inventory.get(item_id, 0))

    def rescue_crew_member(self, crew_id):
        if crew_id not in CREW_SPECS:
            return False
        self.rescued_crew.add(crew_id)
        self.map_rescued_crew.add(crew_id)
        self._sync_active_allies()
        spec = CREW_SPECS[crew_id]
        self.add_floating_text(self.player.centerx, self.player.top - 24, f"ĐÃ GIẢI CỨU {spec['name']}!", GOLD)
        self.show_banner(f"GIẢI CỨU THÀNH CÔNG: {spec['name']} ({spec['role']})!", GOLD, frames=135)
        self.play_sfx("recovery", min_gap_ms=100)
        self.save_now()
        return True

    # -------------------- TIEN TRINH NHIEM VU & DIEU KIEN HOAN THANH --------------------
    def get_mission_checklist(self):
        """Tra ve danh sach chi tiet tung muc tieu nhiem vu cua ban do hien tai + ty le tien do (0..1)."""
        if self.station_map is None:
            return [], 0.0
        obj = self.station_map.objectives
        rows = []

        # 1. Tieu diet quai vat
        for mtype, req in obj.get("kills", {}).items():
            cur = min(req, self.map_kills_by_type.get(mtype, 0))
            mname = MONSTER_SPECS[mtype]["name"]
            rows.append({"label": f"Tiêu diệt {mname}", "cur": cur, "req": req, "done": cur >= req, "kind": "kill"})

        # 2. Thu thap vat pham
        for item_id, req in obj.get("items", {}).items():
            cur = min(req, self.get_item_progress_count(item_id))
            iname = MISSION_ITEMS[item_id]["name"]
            rows.append({"label": f"Thu thập {iname}", "cur": cur, "req": req, "done": cur >= req, "kind": "item"})

        # 3. Sua chua / Khoi phuc he thong
        for term_id in obj.get("repairs", []):
            done = term_id in self.map_completed_repairs
            tname = "Khôi phục hệ thống điện" if term_id == "power_grid" else "Khôi phục hệ thống liên lạc"
            rows.append({"label": tname, "cur": 1 if done else 0, "req": 1, "done": done, "kind": "repair"})

        # 4. Giai cuu phi hanh doan
        for crew_id in obj.get("rescue", []):
            done = crew_id in self.map_rescued_crew
            cname = CREW_SPECS[crew_id]["name"]
            rows.append({"label": f"Giải cứu {cname}", "cur": 1 if done else 0, "req": 1, "done": done, "kind": "rescue"})

        total_steps = sum(r["req"] for r in rows)
        done_steps = sum(r["cur"] for r in rows)
        ratio = (done_steps / float(total_steps)) if total_steps > 0 else 1.0
        return rows, ratio

    def check_mission_completed(self):
        if self.station_map is None or self.game_state != "playing":
            return False
        rows, _ = self.get_mission_checklist()
        if not rows or not all(r["done"] for r in rows):
            return False

        # Tat ca dieu kien da dat -> Mo khoa man tiep theo & chuyen sang MISSION COMPLETED
        mid = self.station_map.id
        self.completed_maps.add(mid)
        if mid < 3:
            self.unlocked_map = max(self.unlocked_map, mid + 1)
        self.scanner_open = False
        self.save_now()
        self.game_state = "mission_completed"
        self.play_sfx("recovery", min_gap_ms=100)
        return True

    # -------------------- COT TRUYEN & HUONG DAN --------------------
    def open_info_screen(self, screen_name):
        self.info_scroll_y = 0
        self.info_max_scroll = 0
        self.game_state = screen_name

    def scroll_info(self, delta_y):
        self.info_scroll_y = max(0, min(self.info_max_scroll, self.info_scroll_y + delta_y))

    def open_story(self, chapter_key, next_action):
        if chapter_key not in STORY_CHAPTERS:
            self._finish_story_action(next_action)
            return
        self.story_chapter = chapter_key
        self.story_slide_idx = 0
        self.story_char_count = 0.0
        self.story_next_action = next_action
        self.story_last_tick = pygame.time.get_ticks()
        self.game_state = "story"
        self.sync_bgm()

    def get_current_story_slide(self):
        ch = STORY_CHAPTERS.get(self.story_chapter)
        if not ch or not ch["slides"]:
            return ("", "alien_hunter", "")
        idx = max(0, min(len(ch["slides"]) - 1, self.story_slide_idx))
        return ch["slides"][idx]

    def update_story(self, now):
        if self.story_last_tick <= 0:
            self.story_last_tick = now
            return
        dt_ms = min(100, max(0, now - self.story_last_tick))
        self.story_last_tick = now
        _, _, full_text = self.get_current_story_slide()
        if self.story_char_count < len(full_text):
            self.story_char_count = min(float(len(full_text)), self.story_char_count + dt_ms * 0.05)

    def advance_story(self):
        ch = STORY_CHAPTERS.get(self.story_chapter)
        if not ch:
            self._finish_story_action(self.story_next_action)
            return
        _, _, full_text = self.get_current_story_slide()
        if int(self.story_char_count) < len(full_text):
            self.story_char_count = float(len(full_text))
            return
        if self.story_slide_idx + 1 < len(ch["slides"]):
            self.story_slide_idx += 1
            self.story_char_count = 0.0
            self.story_last_tick = pygame.time.get_ticks()
            return
        self._finish_story_action(self.story_next_action)

    def skip_story(self):
        self._finish_story_action(self.story_next_action)

    def _finish_story_action(self, action):
        if self.story_chapter == "prologue" and not self.has_seen_intro_story:
            self.has_seen_intro_story = True
            self.save_now()
        kind, payload = action
        if kind == "start_map":
            self.start_map(payload)
        elif kind == "state":
            self.game_state = payload
        else:
            self.game_state = "home"
        self.sync_bgm()
