import math
import random
import pygame

from game.buffs import (
    ALL_BUFF_IDS,
    BUFF_DEFINITIONS,
    BUFF_DROP_CHANCE,
    MAX_BUFF_DROPS_ON_SCREEN,
    compute_stack_bonus,
    pick_random_level_up_choices,
)
from game.config import (
    BOSS_WARNING_DURATION_MS,
    CYAN,
    GREEN,
    HEIGHT,
    MAX_METEORS,
    MAX_PARTICLES,
    ORANGE,
    PURPLE,
    RED,
    STAGE_CONFIG,
    STAGE_TARGETS,
    WAVE_REST_DURATION_MS,
    WEBCAM_CORNER_ORDER,
    WEBCAM_POSITIONS,
    WEBCAM_SIZE,
    WIDTH,
    YELLOW,
)
from game.save_system import load_progress, save_progress
from game.story_data import STORY_CHAPTERS

# Cau hinh 5 loai quai thuong/tinh nhue (+ Boss la loai thu 6)
ENEMY_TYPES = {
    "scout": {
        "name": "SCOUT",
        "tier": "normal",
        "exp_reward": 10,
        "score_reward": 10,
        "rect_size": (46, 40),
        "hp_base": 2.0,
        "speed_mult": 1.0,
        "can_shoot": False,
        "multi_shot": 1,
        "shot_interval_ms": 2600,
        "bullet_sprite": "laser_red",
        "bullet_color": ORANGE,
        "bullet_size": (12, 26),
        "bullet_speed": 5.5,
        "bullet_damage": 5,
        "explosion_color": RED,
    },
    "kamikaze": {
        "name": "KAMIKAZE",
        "tier": "normal",
        "exp_reward": 10,
        "score_reward": 15,
        "rect_size": (48, 40),
        "hp_base": 2.0,
        "speed_mult": 1.55,
        "can_shoot": False,
        "multi_shot": 1,
        "shot_interval_ms": 9999,
        "bullet_sprite": "laser_green",
        "bullet_color": GREEN,
        "bullet_size": (12, 26),
        "bullet_speed": 6.0,
        "bullet_damage": 6,
        "explosion_color": GREEN,
    },
    "shooter": {
        "name": "SHOOTER",
        "tier": "strong",
        "exp_reward": 20,
        "score_reward": 20,
        "rect_size": (54, 46),
        "hp_base": 3.5,
        "speed_mult": 1.0,
        "can_shoot": True,
        "multi_shot": 1,
        "shot_interval_ms": 1450,
        "bullet_sprite": "laser_purple",
        "bullet_color": PURPLE,
        "bullet_size": (14, 30),
        "bullet_speed": 6.0,
        "bullet_damage": 8,
        "explosion_color": PURPLE,
    },
    "tank": {
        "name": "TANK",
        "tier": "strong",
        "exp_reward": 20,
        "score_reward": 25,
        "rect_size": (64, 52),
        "hp_base": 7.0,
        "speed_mult": 0.55,
        "can_shoot": True,
        "multi_shot": 1,
        "shot_interval_ms": 2100,
        "bullet_sprite": "plasma_bullet",
        "bullet_color": CYAN,
        "bullet_size": (20, 20),
        "bullet_speed": 4.8,
        "bullet_damage": 10,
        "explosion_color": CYAN,
    },
    "elite": {
        "name": "ELITE",
        "tier": "strong",
        "exp_reward": 20,
        "score_reward": 35,
        "rect_size": (62, 52),
        "hp_base": 8.0,
        "speed_mult": 1.15,
        "can_shoot": True,
        "multi_shot": 3,
        "shot_interval_ms": 1550,
        "bullet_sprite": "laser_purple",
        "bullet_color": YELLOW,
        "bullet_size": (14, 28),
        "bullet_speed": 6.5,
        "bullet_damage": 9,
        "explosion_color": YELLOW,
    },
}


class GameState:
    """Luu tru va quan ly toan bo trang thai, EXP, cap do, buff va tien trinh game."""

    def __init__(self, load_save=True):
        self.game_state = "home"
        self.resume_state = "playing"
        self.selected_stage = 1
        self.unlocked_stage = 3

        self.player = pygame.Rect(WIDTH // 2 - 26, HEIGHT - 110, 52, 50)
        self.player_hp = 100
        self.player_max_hp = 100
        self.base_player_speed = 6
        self.base_laser_damage = 1.0
        self.base_missile_damage = 18.0
        self.base_fire_delay = 300  # Laser kep hoi chieu 0.3 giay

        self.score = 0
        self.stage_kills = 0
        self.stage_spawned = 0

        # He thong 4 Wave cho moi man choi
        self.current_wave = 1
        self.total_waves = 4
        self.wave_target = 10
        self.wave_spawned = 0
        self.wave_kills = 0
        self.wave_clear_timer_ms = 0
        self.boss_warning_timer_ms = 0
        self.boss_intro_triggered = False
        self.boss_spawned = False

        # He thong EXP, cap do (khong gioi han) va lich su nang cap
        self.level = 1
        self.xp = 0
        self.xp_to_next = 100
        self.chosen_upgrades = {}

        # Buff dang hoat dong trong man choi (timed va stage-long; KHONG luu vao save_game.json)
        self.active_buffs = {}
        self.level_up_choices = []
        self.level_up_effect_timer = 0
        self.pickup_banner_text = ""
        self.pickup_banner_color = YELLOW
        self.pickup_banner_timer = 0

        self.bullets = []
        self.rockets = []
        self.enemies = []
        self.meteors = []
        self.enemy_bullets = []
        self.buff_drops = []
        self.explosions = []
        self.energy_blasts = []
        self.lightning_bolts = []
        self.teleport_effects = []
        self.ultimate_effects = []
        self.floating_texts = []
        self.particles = []
        self.stars = self._create_stars()

        # Trang thai 7 ky nang chien dau cua TAY PHAI + Ultimate Huy diet thien ha
        self.laser_firing = False
        self.skills = self._create_skills_state()
        self.ultimate_energy = 0.0
        self.ultimate_hold_ms = 0
        self.ultimate_hold_target_ms = 1500
        self.teleport_invuln_ms = 0
        self.pending_keyboard_skills = []

        self.boss = None
        self.boss_hp = 0.0
        self.boss_max_hp = 0.0
        self.boss_phase = 1
        self.boss_direction = 1
        self.boss_last_shot = 0
        self.boss_last_summon = 0
        self.boss_last_heavy = 0
        self.boss_active = False

        self.enemy_direction = 1
        self.last_enemy_shot_time = 0
        self.last_kamikaze_time = 0
        self.last_enemy_time = 0
        self.last_meteor_time = 0
        self.last_laser_time = 0
        self.last_rocket_time = 0
        self.last_play_tick = 0
        self.pause_was_active = False

        self.hand_shield = False
        self.keyboard_shield = False
        self.keyboard_shoot = False
        self.keyboard_missile = False

        # Mac dinh dat khung webcam o goc duoi phai de nhin ro toan bo man choi
        self.webcam_corner = "bottom_right"

        # Trang thai Cot truyen & Gioi thieu (cuon trang muot)
        self.has_seen_intro_story = False
        self.story_chapter = "prologue"
        self.story_slide_idx = 0
        self.story_char_count = 0.0
        self.story_next_action = ("state", "home")
        self.story_last_tick = 0
        self.pending_story = None
        self.info_scroll_y = 0
        self.info_max_scroll = 0

        if load_save:
            load_progress(self)

        # Khi bat dau game lan dau, tu dong hien thi phan gioi thieu cot truyen
        if load_save and not self.has_seen_intro_story:
            self.open_story("prologue", ("state", "home"))

    @staticmethod
    def _create_skills_state():
        return {
            "laser": {"duration_ms": 0, "cooldown_ms": 300, "active_ms": 0, "cd_ms": 0},
            "shield": {"duration_ms": 3000, "cooldown_ms": 10000, "active_ms": 0, "cd_ms": 0},
            "missile": {"duration_ms": 0, "cooldown_ms": 5000, "active_ms": 0, "cd_ms": 0},
            "lightning": {"duration_ms": 0, "cooldown_ms": 12000, "active_ms": 0, "cd_ms": 0},
            "space_bomb": {"duration_ms": 0, "cooldown_ms": 20000, "active_ms": 0, "cd_ms": 0},
            "teleport": {"duration_ms": 0, "cooldown_ms": 8000, "active_ms": 0, "cd_ms": 0},
        }

    def get_cooldown_factor(self):
        """He so giam hoi chieu ky nang tu buff GIAM HOI CHIEU (toi da -50%)."""
        red = compute_stack_bonus(
            "cooldown_reduction", self.get_buff_stacks("cooldown_reduction")
        )
        return max(0.50, 1.0 - red)

    def get_skill_cooldown_ms(self, skill_name):
        base_cd = self.skills[skill_name]["cooldown_ms"]
        if skill_name == "laser":
            return self.get_fire_delay_ms()
        return max(500, int(round(base_cd * self.get_cooldown_factor())))

    def get_shield_duration_ms(self):
        bonus_sec = compute_stack_bonus(
            "shield_upgrade", self.get_buff_stacks("shield_upgrade")
        )
        return int(3000 + bonus_sec * 1000)

    def add_ultimate_energy(self, amount):
        self.ultimate_energy = min(100.0, self.ultimate_energy + float(amount))

    def update_skills(self, dt_ms):
        """Cap nhat thoi gian hieu luc, hoi chieu va hieu ung hinh anh cua 7 ky nang."""
        if dt_ms <= 0:
            return
        for sk in self.skills.values():
            if sk["active_ms"] > 0:
                sk["active_ms"] = max(0, sk["active_ms"] - dt_ms)
            if sk["cd_ms"] > 0:
                sk["cd_ms"] = max(0, sk["cd_ms"] - dt_ms)

        if self.teleport_invuln_ms > 0:
            self.teleport_invuln_ms = max(0, self.teleport_invuln_ms - dt_ms)

        for blast in self.energy_blasts[:]:
            blast["radius"] += blast.get("speed", 16)
            blast["alpha"] = max(
                0, int(255 * (1.0 - blast["radius"] / blast["max_radius"]))
            )
            if blast["radius"] >= blast["max_radius"]:
                self.energy_blasts.remove(blast)

        for bolt in self.lightning_bolts[:]:
            bolt["life"] -= 1
            if bolt["life"] <= 0:
                self.lightning_bolts.remove(bolt)

        for tp in self.teleport_effects[:]:
            tp["life"] -= 1
            if tp["life"] <= 0:
                self.teleport_effects.remove(tp)

        for ult in self.ultimate_effects[:]:
            ult["life"] -= 1
            if ult["life"] <= 0:
                self.ultimate_effects.remove(ult)

    # -------------------- CHI SO TINH TOAN TU BUFF & KY NANG --------------------
    def get_buff_stacks(self, buff_id):
        entry = self.active_buffs.get(buff_id)
        return entry["stacks"] if entry else 0

    def get_player_speed(self):
        bonus = compute_stack_bonus("speed", self.get_buff_stacks("speed"))
        return max(1, int(self.base_player_speed * (1.0 + bonus) + 0.5))

    def get_laser_damage(self):
        dmg_bonus = compute_stack_bonus("damage", self.get_buff_stacks("damage"))
        triple_stacks = self.get_buff_stacks("triple_shot")
        triple_extra = (
            compute_stack_bonus("triple_shot", triple_stacks) if triple_stacks > 1 else 0.0
        )
        return round(self.base_laser_damage * (1.0 + dmg_bonus + triple_extra), 2)

    def get_missile_damage(self):
        bonus = compute_stack_bonus("missile_power", self.get_buff_stacks("missile_power"))
        double_stacks = self.get_buff_stacks("double_missile")
        double_extra = (
            compute_stack_bonus("double_missile", double_stacks) if double_stacks > 1 else 0.0
        )
        return round(self.base_missile_damage * (1.0 + bonus + double_extra), 2)

    def get_fire_delay_ms(self):
        rapid_red = compute_stack_bonus("rapid_fire", self.get_buff_stacks("rapid_fire"))
        cd_factor = self.get_cooldown_factor()
        return max(90, int(round(self.base_fire_delay * (1.0 - rapid_red) * cd_factor)))

    def get_score_multiplier(self):
        bonus = compute_stack_bonus("lucky_gold", self.get_buff_stacks("lucky_gold"))
        return 1.0 + bonus

    def get_exp_multiplier(self):
        bonus = compute_stack_bonus("exp_boost", self.get_buff_stacks("exp_boost"))
        return 1.0 + bonus

    def shield_is_active(self):
        return (
            self.skills["shield"]["active_ms"] > 0
            or ("shield" in self.active_buffs)
            or self.teleport_invuln_ms > 0
            or self.keyboard_shield
        )

    def double_missile_is_active(self):
        return "double_missile" in self.active_buffs

    def triple_shot_is_active(self):
        return "triple_shot" in self.active_buffs

    # -------------------- SAO NEN & WEBCAM --------------------
    @staticmethod
    def _create_stars(count=110):
        stars = []
        for _ in range(count):
            stars.append(
                [
                    random.randint(0, WIDTH),
                    random.randint(0, HEIGHT),
                    random.randint(1, 4),
                    random.choice([1, 1, 1, 2]),
                ]
            )
        return stars

    def update_stars(self):
        for star in self.stars:
            star[1] += star[2]
            if star[1] > HEIGHT:
                star[1] = 0
                star[0] = random.randint(0, WIDTH)

    def cycle_webcam_corner(self):
        idx = WEBCAM_CORNER_ORDER.index(self.webcam_corner)
        self.webcam_corner = WEBCAM_CORNER_ORDER[(idx + 1) % len(WEBCAM_CORNER_ORDER)]

    def get_webcam_rect(self):
        pos = WEBCAM_POSITIONS.get(self.webcam_corner)
        if pos is None:
            return None
        return pygame.Rect(pos[0], pos[1], WEBCAM_SIZE[0], WEBCAM_SIZE[1])

    # -------------------- HIEU UNG NO, HAT & THONG BAO --------------------
    def add_explosion(self, x, y, color=ORANGE, size="medium"):
        frame_delay = 5 if size == "boss" else 4
        self.explosions.append(
            {
                "x": x,
                "y": y,
                "size": size,
                "frame": 0,
                "timer": 0,
                "frame_delay": frame_delay,
            }
        )
        for _ in range(8):
            if len(self.particles) >= MAX_PARTICLES:
                break
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(1.2, 4.0)
            self.particles.append(
                {
                    "x": x,
                    "y": y,
                    "vx": math.cos(angle) * speed,
                    "vy": math.sin(angle) * speed,
                    "life": random.randint(12, 22),
                    "color": color,
                    "size": random.randint(2, 4),
                }
            )

    def add_floating_text(self, x, y, text, color=YELLOW):
        self.floating_texts.append(
            {"x": x, "y": y, "text": text, "color": color, "life": 55}
        )

    def show_pickup_banner(self, text, color=YELLOW, frames=90):
        self.pickup_banner_text = text
        self.pickup_banner_color = color
        self.pickup_banner_timer = frames

    def update_particles(self):
        for p in self.particles[:]:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["life"] -= 1
            if p["life"] <= 0:
                self.particles.remove(p)

        for exp in self.explosions[:]:
            exp["timer"] += 1
            if exp["timer"] >= exp["frame_delay"]:
                exp["timer"] = 0
                exp["frame"] += 1
                if exp["frame"] >= 6:
                    self.explosions.remove(exp)

        for ft in self.floating_texts[:]:
            ft["y"] -= 1
            ft["life"] -= 1
            if ft["life"] <= 0:
                self.floating_texts.remove(ft)

        if self.pickup_banner_timer > 0:
            self.pickup_banner_timer -= 1
        if self.level_up_effect_timer > 0:
            self.level_up_effect_timer -= 1

    # -------------------- HE THONG BUFF & DEM NGUOC --------------------
    def update_active_buffs(self, dt_ms):
        """Giam thoi gian buff co han khi game dang chay; het gio tu dong xoa hieu ung."""
        if dt_ms <= 0:
            return
        for buff_id in list(self.active_buffs.keys()):
            entry = self.active_buffs[buff_id]
            if entry["remaining_ms"] is not None:
                entry["remaining_ms"] -= dt_ms
                if entry["remaining_ms"] <= 0:
                    del self.active_buffs[buff_id]

    def activate_buff(self, buff_id, from_level_up=False):
        """Ap dung hieu ung cho 1 trong 10 loai buff (ho tro cong don co gioi han)."""
        spec = BUFF_DEFINITIONS.get(buff_id)
        if spec is None:
            return

        scope = spec["scope"]
        if buff_id == "max_health":
            cap = spec.get("max_hp_cap", 300)
            self.player_max_hp = min(cap, self.player_max_hp + 25)
            self.player_hp = min(self.player_max_hp, self.player_hp + 25)
        elif buff_id == "heal":
            self.player_hp = min(self.player_max_hp, self.player_hp + 30)
        elif buff_id == "shield":
            dur = spec["duration_ms"]
            max_dur = spec.get("max_duration_ms", 20000)
            if "shield" in self.active_buffs:
                entry = self.active_buffs["shield"]
                entry["stacks"] += 1
                entry["remaining_ms"] = min(max_dur, entry["remaining_ms"] + 5000)
                entry["duration_ms"] = max(entry["duration_ms"], entry["remaining_ms"])
            else:
                self.active_buffs["shield"] = {
                    "stacks": 1,
                    "duration_ms": dur,
                    "remaining_ms": dur,
                }
        elif scope == "timed":
            dur = spec["duration_ms"]
            if buff_id in self.active_buffs:
                entry = self.active_buffs[buff_id]
                entry["stacks"] += 1
                entry["remaining_ms"] = dur
                entry["duration_ms"] = dur
            else:
                self.active_buffs[buff_id] = {
                    "stacks": 1,
                    "duration_ms": dur,
                    "remaining_ms": dur,
                }
        elif scope == "stage":
            if buff_id in self.active_buffs:
                self.active_buffs[buff_id]["stacks"] += 1
            else:
                self.active_buffs[buff_id] = {
                    "stacks": 1,
                    "duration_ms": None,
                    "remaining_ms": None,
                }

        if from_level_up:
            self.chosen_upgrades[buff_id] = self.chosen_upgrades.get(buff_id, 0) + 1

        self.add_floating_text(
            self.player.centerx,
            self.player.top - 14,
            spec["name"],
            spec["color"],
        )
        self.show_pickup_banner(f"ĐÃ KÍCH HOẠT: {spec['name']}!", spec["color"])

    def spawn_buff_drop(self, x, y, buff_id=None):
        """Tao 1 vat pham buff roi (gioi han so luong tren man de khong roi mat)."""
        if len(self.buff_drops) >= MAX_BUFF_DROPS_ON_SCREEN:
            return
        chosen_id = buff_id if buff_id in BUFF_DEFINITIONS else random.choice(ALL_BUFF_IDS)
        spec = BUFF_DEFINITIONS[chosen_id]
        self.buff_drops.append(
            {
                "id": chosen_id,
                "name": spec["name"],
                "icon": spec["icon"],
                "color": spec["color"],
                "rect": pygame.Rect(x - 19, y - 19, 38, 38),
                "speed": 2.4,
            }
        )

    def collect_buff_drop(self, drop):
        """Xu ly khi tau nguoi choi cham vao buff roi tu quai."""
        self.activate_buff(drop["id"], from_level_up=False)
        self.show_pickup_banner(f"NHẶT BUFF: {drop['name']}!", drop["color"])

    # -------------------- COT TRUYEN & MAN HINH GIOI THIEU --------------------
    def open_info_screen(self, screen_name):
        """Mo 1 trang trong muc Gioi Thieu va dat lai vi tri cuon trang."""
        self.info_scroll_y = 0
        self.info_max_scroll = 0
        self.game_state = screen_name

    def scroll_info(self, delta_y):
        self.info_scroll_y = max(0, min(self.info_max_scroll, self.info_scroll_y + delta_y))

    def open_story(self, chapter_key, next_action):
        """Mo 1 doan hoi thoai cot truyen voi hieu ung chu chay tu tu."""
        if chapter_key not in STORY_CHAPTERS:
            self._run_story_action(next_action)
            return
        self.story_chapter = chapter_key
        self.story_slide_idx = 0
        self.story_char_count = 0.0
        self.story_next_action = next_action
        self.story_last_tick = pygame.time.get_ticks()
        self.game_state = "story"

    def begin_stage_with_story(self, stage_number):
        """Hien thi hoi thoai nhiem vu truoc moi man choi, sau do vao tran."""
        chapter = f"stage_{stage_number}_intro"
        self.selected_stage = stage_number
        self.open_story(chapter, ("start_stage", stage_number))

    def update_story(self, now):
        """Tang dan so ky tu hien thi cua doan hoi thoai (khong dung time.sleep)."""
        if self.game_state != "story":
            return
        if self.story_last_tick <= 0:
            self.story_last_tick = now
        dt_ms = min(100, max(0, now - self.story_last_tick))
        self.story_last_tick = now

        slides = STORY_CHAPTERS[self.story_chapter]["slides"]
        if 0 <= self.story_slide_idx < len(slides):
            full_len = len(slides[self.story_slide_idx][2])
            self.story_char_count = min(
                float(full_len), self.story_char_count + dt_ms * 0.055
            )

    def advance_story(self):
        """Nhan TIEP TUC: hien het cau dang chay hoac sang cau tiep theo / ket thuc."""
        if self.game_state != "story":
            return
        slides = STORY_CHAPTERS[self.story_chapter]["slides"]
        if 0 <= self.story_slide_idx < len(slides):
            full_len = len(slides[self.story_slide_idx][2])
            if int(self.story_char_count) < full_len:
                self.story_char_count = float(full_len)
                return

        if self.story_slide_idx + 1 < len(slides):
            self.story_slide_idx += 1
            self.story_char_count = 0.0
            self.story_last_tick = pygame.time.get_ticks()
        else:
            self.skip_story()

    def skip_story(self):
        """Nhan BO QUA: bo qua doan cot truyen hien tai va chuyen sang man dich."""
        if self.story_chapter == "prologue":
            self.has_seen_intro_story = True
            save_progress(self)
        action = self.story_next_action
        self._run_story_action(action)

    def _run_story_action(self, action):
        kind, payload = action
        if kind == "start_stage":
            self.start_stage(payload)
        elif kind == "spawn_boss":
            self.create_boss()
            self.last_play_tick = pygame.time.get_ticks()
            self.game_state = "playing"
        else:
            self.game_state = payload

    # -------------------- HE THONG EXP & LEN CAP --------------------
    def _trigger_level_up(self):
        self.xp -= self.xp_to_next
        self.level += 1
        self.xp_to_next = 100 + (self.level - 1) * 50
        self.level_up_choices = pick_random_level_up_choices(3)
        self.level_up_effect_timer = 45
        if self.game_state != "level_up":
            self.resume_state = self.game_state
        self.game_state = "level_up"
        save_progress(self)

    def add_experience(self, base_amount):
        """Cong EXP (co ap dung buff Tang Kinh Nghiem) va kiem tra len cap."""
        gained = max(1, int(round(base_amount * self.get_exp_multiplier())))
        self.xp += gained
        if self.xp >= self.xp_to_next and self.game_state != "level_up":
            self._trigger_level_up()
        return gained

    def choose_level_up_buff(self, slot_number):
        """
        Nguoi choi chon 1 trong 3 the buff (slot_number = 1, 2, 3).
        Dam bao dong bang nang cap, tiep tuc game an toan khong loi resume_state.
        """
        index = slot_number - 1
        if self.game_state != "level_up":
            return False
        if index < 0 or index >= len(self.level_up_choices):
            return False

        chosen_id = self.level_up_choices[index]
        spec = BUFF_DEFINITIONS.get(chosen_id)
        self.activate_buff(chosen_id, from_level_up=True)
        self.level_up_choices = []

        # Hieu ung xac nhan "DA CHON NANG CAP!" khi chon thanh cong
        if spec is not None:
            self.show_pickup_banner(f"ĐÃ CHỌN NÂNG CẤP: {spec['name']}!", YELLOW, frames=100)
            self.add_floating_text(
                self.player.centerx, self.player.top - 26, "ĐÃ CHỌN NÂNG CẤP!", YELLOW
            )
            self.energy_blasts.append(
                {
                    "x": self.player.centerx,
                    "y": self.player.centery,
                    "radius": 24,
                    "max_radius": 140,
                    "speed": 10,
                    "alpha": 230,
                    "color": YELLOW,
                }
            )

        # Luon khoi phuc trang thai truoc khi len cap (khong bao gio ket o level_up)
        target_state = self.resume_state if self.resume_state != "level_up" else "playing"
        self.game_state = target_state
        self.last_play_tick = pygame.time.get_ticks()
        self.pending_keyboard_skills.clear()
        save_progress(self)

        # Neu EXP con du cho cap tiep theo -> hien thi bang chon cap ke tiep
        if self.xp >= self.xp_to_next:
            self._trigger_level_up()
            return True

        # Neu co doan cot truyen cho (sau khi qua man / ha Boss), mo ngay sau khi chon buff xong
        if self.pending_story is not None:
            chapter_key, next_action = self.pending_story
            self.pending_story = None
            self.open_story(chapter_key, next_action)
        return True

    def save_now(self):
        return save_progress(self)

    def reset_campaign(self):
        self.level = 1
        self.xp = 0
        self.xp_to_next = 100
        self.chosen_upgrades = {}
        self.active_buffs = {}
        self.level_up_choices = []
        self.player_max_hp = 100
        self.player_hp = 100
        self.score = 0
        self.unlocked_stage = 3
        save_progress(self)

    # -------------------- KHOI TAO MAN CHOI, WAVE & 6 LOAI QUAI --------------------
    def get_stage_cfg(self):
        return STAGE_CONFIG[self.selected_stage]

    def get_boss_phase(self):
        """Xac dinh giai doan chien dau cua Boss (1, 2 hoac 3) dua tren ty le mau."""
        if self.boss is None or self.boss_max_hp <= 0:
            return 1
        ratio = self.boss_hp / self.boss_max_hp
        if ratio > 0.66:
            return 1
        if ratio > 0.33:
            return 2
        return 3

    def count_wave_enemies_alive(self):
        return sum(1 for e in self.enemies if not e.get("is_minion", False))

    def count_boss_minions_alive(self):
        return sum(1 for e in self.enemies if e.get("is_minion", False))

    def get_wave_target(self, wave_num):
        cfg = self.get_stage_cfg()
        sizes = cfg.get("wave_sizes")
        if sizes and 1 <= wave_num <= len(sizes):
            return sizes[wave_num - 1]
        return cfg["wave_size"]

    def start_stage(self, stage_number):
        self.selected_stage = stage_number
        cfg = self.get_stage_cfg()
        self.resume_state = "playing"
        self.player.center = (WIDTH // 2, HEIGHT - 100)
        self.player_hp = self.player_max_hp
        self.stage_kills = 0
        self.stage_spawned = 0

        # Khoi tao Wave 1 cua man choi
        self.current_wave = 1
        self.total_waves = cfg["waves"]
        self.wave_target = self.get_wave_target(1)
        self.wave_spawned = 0
        self.wave_kills = 0
        self.wave_clear_timer_ms = 0
        self.boss_warning_timer_ms = 0
        self.boss_intro_triggered = False
        self.boss_spawned = False
        self.pending_story = None

        # Bat dau luot moi: xoa buff tam thoi/buff trong man, giu nguyen cap do, EXP, mau toi da
        self.active_buffs = {}
        self.level_up_choices = []
        self.pickup_banner_timer = 0
        self.level_up_effect_timer = 0

        self.bullets = []
        self.rockets = []
        self.enemies = []
        self.meteors = []
        self.enemy_bullets = []
        self.buff_drops = []
        self.explosions = []
        self.energy_blasts = []
        self.lightning_bolts = []
        self.teleport_effects = []
        self.ultimate_effects = []
        self.floating_texts = []
        self.particles = []

        self.laser_firing = False
        self.skills = self._create_skills_state()
        self.ultimate_energy = 0.0
        self.ultimate_hold_ms = 0
        self.teleport_invuln_ms = 0
        self.pending_keyboard_skills = []

        self.boss = None
        self.boss_hp = 0.0
        self.boss_max_hp = 0.0
        self.boss_phase = 1
        self.boss_active = False
        self.boss_direction = 1

        self.enemy_direction = 1

        self.keyboard_shield = False
        self.keyboard_shoot = False
        self.keyboard_missile = False
        self.hand_shield = False

        now = pygame.time.get_ticks()
        self.last_play_tick = now
        self.last_enemy_time = now
        self.last_enemy_shot_time = now
        self.last_kamikaze_time = now
        self.last_meteor_time = now
        self.last_laser_time = 0
        self.last_rocket_time = 0
        self.game_state = "playing"

        # Sinh ngay mot nhom quai dau tien (khong vuot qua max_alive va wave_target)
        initial_burst = min(cfg["max_alive"], self.wave_target, 4)
        for _ in range(initial_burst):
            self.spawn_single_enemy(now=now)

    def _pick_weighted_enemy_type(self):
        pool = self.get_stage_cfg()["enemy_pool"]
        types = [t for t, _ in pool]
        weights = [w for _, w in pool]
        return random.choices(types, weights=weights, k=1)[0]

    def spawn_single_enemy(self, enemy_type=None, is_minion=False, now=None):
        """
        Sinh 1 con quai moi theo cau hinh man & wave:
        - Khong vuot qua so luong quai yeu cau cua Wave (wave_target).
        - Khong vuot qua gioi han quai cung luc cua man (max_alive).
        """
        cfg = self.get_stage_cfg()
        if not is_minion:
            if self.stage_spawned >= cfg["target_kills"] or self.stage_kills >= cfg["target_kills"]:
                return False
            if self.wave_spawned >= self.wave_target:
                return False
            if self.count_wave_enemies_alive() >= cfg["max_alive"]:
                return False

        chosen_type = enemy_type or self._pick_weighted_enemy_type()
        spec = ENEMY_TYPES[chosen_type]
        ew, eh = spec["rect_size"]

        # Chon vi tri xep vao 2 hang tren khong chong de len quai khac
        area_left = 80
        area_right = WIDTH - 230
        row_idx = 0 if chosen_type in ("shooter", "elite") else (1 if chosen_type == "tank" else random.choice([0, 1]))
        target_y = 142 if row_idx == 0 else 214

        best_x = random.randint(area_left + ew // 2, area_right - ew // 2)
        for _ in range(10):
            cand_x = random.randint(area_left + ew // 2, area_right - ew // 2)
            too_close = any(
                abs(e["rect"].centerx - cand_x) < 62 and abs(e["target_y"] - target_y) < 40
                for e in self.enemies
                if not e.get("diving")
            )
            if not too_close:
                best_x = cand_x
                break

        ticks = pygame.time.get_ticks() if now is None else now
        wave_hp_bonus = 1.0 + (self.current_wave - 1) * 0.08
        max_hp = round(spec["hp_base"] * cfg["hp_scale"] * wave_hp_bonus, 1)
        if is_minion:
            max_hp = max(2.0, round(max_hp * 0.65, 1))

        rect = pygame.Rect(best_x - ew // 2, -eh - 10, ew, eh)
        self.enemies.append(
            {
                "type": chosen_type,
                "is_minion": is_minion,
                "exp_reward": spec["exp_reward"],
                "score_reward": spec["score_reward"],
                "rect": rect,
                "target_y": target_y,
                "row": row_idx,
                "dir": random.choice([-1, 1]),
                "speed": (2.0 * spec["speed_mult"] * cfg["speed_scale"]),
                "hp": max_hp,
                "max_hp": max_hp,
                "color": spec["explosion_color"],
                "can_shoot": spec["can_shoot"],
                "multi_shot": spec["multi_shot"],
                "shot_interval_ms": max(
                    700, int(spec["shot_interval_ms"] / cfg["speed_scale"])
                ),
                "last_shot_time": ticks + random.randint(300, 1100),
                "bullet_sprite": spec["bullet_sprite"],
                "bullet_color": spec["bullet_color"],
                "bullet_size": spec["bullet_size"],
                "bullet_speed": spec["bullet_speed"] * cfg["speed_scale"],
                "bullet_damage": max(1, int(round(spec["bullet_damage"] * cfg["damage_scale"]))),
                "diving": False,
                "dive_ready_time": ticks + random.randint(700, 1500),
                "dive_vx": 0.0,
                "dive_vy": 0.0,
            }
        )

        if not is_minion:
            self.wave_spawned += 1
            self.stage_spawned += 1
        return True

    def start_next_wave(self, now=None):
        """Chuyen sang Wave tiep theo sau khi het 3 giay nghi."""
        self.current_wave += 1
        self.wave_target = self.get_wave_target(self.current_wave)
        self.wave_spawned = 0
        self.wave_kills = 0
        self.wave_clear_timer_ms = 0
        ticks = pygame.time.get_ticks() if now is None else now
        self.last_enemy_time = ticks
        cfg = self.get_stage_cfg()
        initial_burst = min(cfg["max_alive"], self.wave_target, 4)
        for _ in range(initial_burst):
            self.spawn_single_enemy(now=ticks)
        self.show_pickup_banner(f"BẮT ĐẦU WAVE {self.current_wave}/{self.total_waves}!", CYAN)

    def trigger_wave_completed(self):
        self.wave_clear_timer_ms = WAVE_REST_DURATION_MS

    def trigger_boss_warning(self):
        self.boss_warning_timer_ms = BOSS_WARNING_DURATION_MS

    def create_meteor(self):
        if len(self.meteors) >= MAX_METEORS:
            return
        size = random.randint(25, 45)
        x = random.randint(20, WIDTH - size - 20)
        self.meteors.append(
            {
                "rect": pygame.Rect(x, -size, size, size),
                "speed": random.randint(2, 4) + self.selected_stage,
                "size": size,
            }
        )

    def create_boss(self):
        # Dam bao chi tao duy nhat 1 Boss cho moi luot choi
        if self.boss_spawned or self.boss is not None:
            return
        now = pygame.time.get_ticks()
        self.boss = pygame.Rect(WIDTH // 2 - 125, 95, 250, 112)
        self.boss_max_hp = 600.0
        self.boss_hp = self.boss_max_hp
        self.boss_phase = 1
        self.boss_active = True
        self.boss_spawned = True
        self.boss_direction = 1
        self.boss_last_shot = now
        self.boss_last_summon = now
        self.boss_last_heavy = now

        # Hieu ung xuat hien hoanh trang cua Boss cuoi
        bx, by = self.boss.center
        self.energy_blasts.append(
            {
                "x": bx,
                "y": by,
                "radius": 28,
                "max_radius": 380,
                "speed": 18,
                "alpha": 255,
                "color": RED,
            }
        )
        self.add_explosion(bx, by, RED, size="large")
        self.add_explosion(bx - 80, by, PURPLE, size="medium")
        self.add_explosion(bx + 80, by, PURPLE, size="medium")
        self.show_pickup_banner("CHÚA TỂ HẮC ÁM - DARK EMPEROR ĐÃ XUẤT HIỆN!", RED, frames=130)

    def destroy_enemy(self, enemy, explosion_size="medium", grant_ultimate=True):
        if enemy in self.enemies:
            self.enemies.remove(enemy)
            ex, ey = enemy["rect"].centerx, enemy["rect"].centery
            self.add_explosion(ex, ey, enemy["color"], size=explosion_size)

            base_score = enemy.get("score_reward", 10)
            self.score += int(round(base_score * self.get_score_multiplier()))

            if not enemy.get("is_minion", False):
                self.stage_kills += 1
                self.wave_kills += 1

            # Tich nang luong Ultimate khi tieu diet quai (+5% thuong, +8% manh)
            if grant_ultimate:
                ult_gain = 8.0 if enemy.get("exp_reward", 10) >= 20 else 5.0
                self.add_ultimate_energy(ult_gain)

            # 20% co hoi roi buff ngau nhien (toi da 3 buff tren man)
            if random.random() < BUFF_DROP_CHANCE:
                self.spawn_buff_drop(ex, ey)

            # Cong EXP: quai thuong 10 EXP, quai manh 20 EXP
            self.add_experience(enemy.get("exp_reward", 10))
