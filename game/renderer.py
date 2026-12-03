import math
import pygame

from game.buffs import BUFF_DEFINITIONS, get_buff_stat_preview
from game.config import (
    BACK_BUTTON,
    BLACK,
    BLUE,
    CYAN,
    GREEN,
    HEIGHT,
    HOME_EXIT_BUTTON,
    HOME_INTRO_BUTTON,
    HOME_PLAY_BUTTON,
    HOME_STAGE_BUTTON,
    LEVEL_UP_CARD_RECTS,
    MUTED,
    ORANGE,
    PANEL,
    PURPLE,
    RED,
    STAGE_BUTTONS,
    STAGE_CONFIG,
    STAGE_NAMES,
    STAGE_TARGETS,
    VICTORY_HOME_BUTTON,
    WHITE,
    WIDTH,
    YELLOW,
)
from game.intro_views import (
    draw_boss_info,
    draw_buff_info,
    draw_enemy_info,
    draw_how_to_play,
    draw_intro_menu,
    draw_story,
)
from game.sprites import SpriteManager


class Renderer:
    """Dam nhan toan bo viec ve giao dien, doi tuong, HUD, bang buff va cac man hinh game."""

    def __init__(self, screen):
        self.screen = screen
        self.sprites = SpriteManager()
        # Dung Tahoma/Segoe UI de hien thi dau tieng Viet ro net tren Windows
        font_name = "Tahoma"
        self.font = pygame.font.SysFont(font_name, 20, bold=True)
        self.small_font = pygame.font.SysFont(font_name, 15)
        self.small_bold = pygame.font.SysFont(font_name, 15, bold=True)
        self.tiny_font = pygame.font.SysFont(font_name, 13)
        self.tiny_bold = pygame.font.SysFont(font_name, 13, bold=True)
        self.big_font = pygame.font.SysFont(font_name, 42, bold=True)
        self.title_font = pygame.font.SysFont(font_name, 50, bold=True)

    # -------------------- HAM VE CO BAN --------------------
    def draw_text(self, text, x, y, color=WHITE, use_font=None):
        font_to_use = use_font or self.font
        image = font_to_use.render(str(text), True, color)
        self.screen.blit(image, (x, y))

    def draw_center(self, text, y, color=WHITE, use_font=None, center_x=None):
        font_to_use = use_font or self.big_font
        cx = WIDTH // 2 if center_x is None else center_x
        image = font_to_use.render(str(text), True, color)
        self.screen.blit(image, image.get_rect(center=(cx, y)))

    def draw_button(self, rect, text, active=True, hovered=False):
        if not active:
            color = (48, 52, 70)
            border = MUTED
        elif hovered:
            color = (48, 130, 200)
            border = YELLOW
        else:
            color = (35, 100, 155)
            border = CYAN
        pygame.draw.rect(self.screen, color, rect, border_radius=12)
        pygame.draw.rect(self.screen, border, rect, 2, border_radius=12)
        btn_font = self.font
        if btn_font.size(text)[0] > rect.width - 20:
            btn_font = self.small_bold
        if btn_font.size(text)[0] > rect.width - 16:
            btn_font = self.tiny_bold
        image = btn_font.render(text, True, WHITE if active else MUTED)
        self.screen.blit(image, image.get_rect(center=rect.center))

    def draw_bar(self, x, y, width, height, value, maximum, color, bg_color=(45, 28, 55)):
        pygame.draw.rect(self.screen, bg_color, (x, y, width, height), border_radius=5)
        if maximum > 0:
            ratio = max(0.0, min(1.0, value / maximum))
            fill = int(width * ratio)
            if fill > 0:
                pygame.draw.rect(self.screen, color, (x, y, fill, height), border_radius=5)
        pygame.draw.rect(self.screen, WHITE, (x, y, width, height), 1, border_radius=5)

    def draw_buff_icon(self, icon_name, center, max_size=34, fallback_color=CYAN):
        icon = self.sprites.get_icon(icon_name, max_size)
        if icon is not None:
            self.screen.blit(icon, icon.get_rect(center=center))
        else:
            # Du phong hinh ve Pygame neu thieu anh PNG
            pygame.draw.circle(self.screen, fallback_color, center, max_size // 2)
            pygame.draw.circle(self.screen, WHITE, center, max_size // 2, 2)

    def draw_background(self, state):
        self.screen.fill(BLACK)
        for star in state.stars:
            pygame.draw.rect(
                self.screen,
                (105, 135, 210),
                (star[0], star[1], star[3], star[3]),
            )

    # -------------------- VE DOI TUONG TRONG MAN --------------------
    def draw_player(self, state):
        x, y = state.player.center
        sprite = self.sprites.get("player_ship")
        if sprite is not None:
            self.screen.blit(sprite, sprite.get_rect(center=(x, y)))
        else:
            pygame.draw.rect(self.screen, ORANGE, (x - 12, y + 17, 8, 15))
            pygame.draw.rect(self.screen, YELLOW, (x - 10, y + 20, 4, 10))
            pygame.draw.rect(self.screen, ORANGE, (x + 4, y + 17, 8, 15))
            pygame.draw.rect(self.screen, YELLOW, (x + 6, y + 20, 4, 10))
            points = [(x, y - 28), (x - 22, y + 20), (x, y + 12), (x + 22, y + 20)]
            pygame.draw.polygon(self.screen, BLUE, points)
            pygame.draw.polygon(self.screen, WHITE, points, 2)
            pygame.draw.rect(self.screen, CYAN, (x - 5, y - 8, 10, 13))

        if state.shield_is_active():
            shield_sprite = self.sprites.get("shield_effect")
            if shield_sprite is not None:
                self.screen.blit(shield_sprite, shield_sprite.get_rect(center=(x, y)))
            else:
                pygame.draw.circle(self.screen, CYAN, (x, y), 44, 3)

    def draw_enemy(self, enemy):
        rect = enemy["rect"]
        x, y = rect.center
        etype = enemy.get("type", "scout")

        # Quai Elite co vong hao quang vang-tim noi bat de de nhan dien
        if etype == "elite":
            ticks = pygame.time.get_ticks()
            r = 38 + int(2 * math.sin(ticks * 0.012))
            aura = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(aura, (255, 200, 50, 50), (r + 2, r + 2), r)
            pygame.draw.circle(aura, (255, 215, 70, 180), (r + 2, r + 2), r - 2, 2)
            self.screen.blit(aura, aura.get_rect(center=(x, y)))

        sprite = self.sprites.get(etype)
        if sprite is not None:
            self.screen.blit(sprite, sprite.get_rect(center=(x, y)))
        else:
            color = enemy["color"]
            points = [
                (x, y + 20),
                (x - 23, y - 15),
                (x - 7, y - 8),
                (x, y - 20),
                (x + 7, y - 8),
                (x + 23, y - 15),
            ]
            pygame.draw.polygon(self.screen, color, points)
            pygame.draw.polygon(self.screen, WHITE, points, 1)
            pygame.draw.rect(self.screen, WHITE, (x - 4, y - 5, 8, 6))

        # Thanh mau nho phia tren moi con quai
        max_hp = enemy.get("max_hp", 1)
        hp = max(0, enemy.get("hp", 0))
        bar_w = max(rect.width, 46)
        bar_h = 6
        bar_x = x - bar_w // 2
        bar_y = rect.y - 12

        ratio = hp / max_hp if max_hp > 0 else 0
        if ratio > 0.5:
            bar_color = GREEN
        elif ratio > 0.25:
            bar_color = YELLOW
        else:
            bar_color = RED

        pygame.draw.rect(
            self.screen, (65, 35, 55), (bar_x, bar_y, bar_w, bar_h), border_radius=3
        )
        fill_w = int(bar_w * ratio)
        if fill_w > 0:
            pygame.draw.rect(
                self.screen, bar_color, (bar_x, bar_y, fill_w, bar_h), border_radius=3
            )
        pygame.draw.rect(
            self.screen, WHITE, (bar_x, bar_y, bar_w, bar_h), 1, border_radius=3
        )

    def draw_boss(self, state):
        if state.boss is None:
            return
        x, y = state.boss.center
        sprite = self.sprites.get("dark_emperor")
        if sprite is not None:
            self.screen.blit(sprite, sprite.get_rect(center=(x, y)))
        else:
            points = [
                (x, y + 55),
                (x - 105, y - 18),
                (x - 68, y - 48),
                (x - 25, y - 28),
                (x, y - 68),
                (x + 25, y - 28),
                (x + 68, y - 48),
                (x + 105, y - 18),
            ]
            pygame.draw.polygon(self.screen, PURPLE, points)
            pygame.draw.polygon(self.screen, (235, 205, 255), points, 3)
            pygame.draw.circle(self.screen, RED, (x, y - 8), 23)
            pygame.draw.circle(self.screen, YELLOW, (x, y - 8), 10)

    def draw_particles(self, state):
        for exp in state.explosions:
            frames = self.sprites.get_explosion_frames(exp.get("size", "medium"))
            if frames and exp["frame"] < len(frames):
                img = frames[exp["frame"]]
                self.screen.blit(img, img.get_rect(center=(int(exp["x"]), int(exp["y"]))))

        for p in state.particles:
            pygame.draw.rect(
                self.screen,
                p["color"],
                (int(p["x"]), int(p["y"]), p["size"], p["size"]),
            )

        for ft in state.floating_texts:
            self.draw_center(
                ft["text"],
                int(ft["y"]),
                ft["color"],
                self.small_bold,
                center_x=int(ft["x"]),
            )

    def draw_buff_drops(self, state):
        """Ve buff roi tu quai kem hieu ung phat sang lung linh."""
        ticks = pygame.time.get_ticks()
        pulse = int(3 * math.sin(ticks * 0.01))
        for drop in state.buff_drops:
            cx, cy = drop["rect"].center
            color = drop["color"]

            # Hao quang phat sang quanh buff
            glow_r = 25 + pulse
            glow_surf = pygame.Surface((glow_r * 2 + 4, glow_r * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(
                glow_surf, (*color, 55), (glow_r + 2, glow_r + 2), glow_r
            )
            pygame.draw.circle(
                glow_surf, (*color, 130), (glow_r + 2, glow_r + 2), max(12, glow_r - 6), 2
            )
            self.screen.blit(glow_surf, glow_surf.get_rect(center=(cx, cy)))

            self.draw_buff_icon(drop["icon"], (cx, cy), max_size=34, fallback_color=color)

    # -------------------- HUD: MAU, EXP & BANG BUFF DANG DUNG --------------------
    def draw_hp_and_exp(self, state):
        # Thanh MAU
        self.draw_text("MÁU", 16, 76, WHITE, self.tiny_bold)
        self.draw_bar(82, 77, 165, 15, state.player_hp, state.player_max_hp, GREEN)
        self.draw_text(
            f"{int(state.player_hp)}/{int(state.player_max_hp)}",
            254,
            76,
            WHITE,
            self.tiny_font,
        )

        # Thanh EXP nam ngay phia duoi thanh mau (mau tim/xanh duong phong cach khong gian)
        self.draw_text(f"LEVEL {state.level}", 16, 98, YELLOW, self.tiny_bold)
        self.draw_bar(
            82,
            99,
            165,
            14,
            state.xp,
            state.xp_to_next,
            (140, 85, 255),
            bg_color=(28, 22, 62),
        )
        self.draw_text(
            f"{state.xp}/{state.xp_to_next} EXP",
            254,
            98,
            CYAN,
            self.tiny_font,
        )

    def draw_energy_blasts(self, state):
        """Ve song xung kich Bom Khong Gian / Ultimate lan rong."""
        for blast in state.energy_blasts:
            r = int(blast["radius"])
            a = int(blast["alpha"])
            if r <= 0 or a <= 0:
                continue
            col = blast.get("color", CYAN)
            surf = pygame.Surface((r * 2 + 8, r * 2 + 8), pygame.SRCALPHA)
            c = (r + 4, r + 4)
            pygame.draw.circle(surf, (*col, min(80, a // 3)), c, r)
            pygame.draw.circle(surf, (*col, a), c, r, 5)
            if r > 28:
                pygame.draw.circle(surf, (235, 248, 255, a), c, r - 14, 2)
            self.screen.blit(surf, surf.get_rect(center=(int(blast["x"]), int(blast["y"]))))

    def draw_lightning_bolts(self, state):
        """Ve tia set nang luong zic-zac noi tu tau qua cac muc tieu bi giat set."""
        ticks = pygame.time.get_ticks()
        flash_img = self.sprites.get("hit_flash_blue")
        for bolt in state.lightning_bolts:
            pts = bolt["points"]
            for i in range(len(pts) - 1):
                x1, y1 = pts[i]
                x2, y2 = pts[i + 1]
                segs = 5
                poly = [(x1, y1)]
                for s in range(1, segs):
                    t = s / segs
                    mx = int(x1 + (x2 - x1) * t)
                    my = int(y1 + (y2 - y1) * t)
                    jitter = int(12 * math.sin((ticks * 0.08) + i * 3 + s * 2.1))
                    poly.append((mx + jitter, my - jitter // 2))
                poly.append((x2, y2))
                pygame.draw.lines(self.screen, CYAN, False, poly, 5)
                pygame.draw.lines(self.screen, WHITE, False, poly, 2)

            for hx, hy in bolt.get("hits", []):
                if flash_img is not None:
                    self.screen.blit(flash_img, flash_img.get_rect(center=(int(hx), int(hy))))
                else:
                    pygame.draw.circle(self.screen, CYAN, (int(hx), int(hy)), 18, 2)

    def draw_teleport_effects(self, state):
        """Ve cong xoan tim tai vi tri di va den khi Dich chuyen."""
        ticks = pygame.time.get_ticks()
        vortex = self.sprites.get("vortex_1" if (ticks // 80) % 2 == 0 else "vortex_2")
        for tp in state.teleport_effects:
            cx, cy = int(tp["x"]), int(tp["y"])
            if vortex is not None:
                self.screen.blit(vortex, vortex.get_rect(center=(cx, cy)))
            else:
                pygame.draw.circle(self.screen, PURPLE, (cx, cy), 34, 3)

    def draw_ultimate_effects(self, state):
        """Ve hieu ung Ultimate HUY DIET THIEN HA (cot laser thien ha + chop sang)."""
        burst = self.sprites.get("energy_burst")
        beam_img = self.sprites.get("laser_effect")
        for ult in state.ultimate_effects:
            ratio = ult["life"] / max(1, ult["max_life"])
            # Chop sang thien ha mo dan
            flash = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            flash.fill((170, 225, 255, int(95 * ratio)))
            self.screen.blit(flash, (0, 0))

            # 5 cot tia laser nang luong quet ngang toan man hinh
            beam_w = max(8, int(36 * ratio))
            for bx in (150, 310, 470, 630, 770):
                beam_surf = pygame.Surface((beam_w + 16, HEIGHT), pygame.SRCALPHA)
                pygame.draw.rect(
                    beam_surf,
                    (90, 235, 255, int(175 * ratio)),
                    (0, 0, beam_w + 16, HEIGHT),
                )
                pygame.draw.rect(
                    beam_surf,
                    (255, 250, 200, int(230 * ratio)),
                    (8, 0, beam_w, HEIGHT),
                )
                self.screen.blit(beam_surf, (bx - (beam_w + 16) // 2, 0))
                if beam_img is not None:
                    self.screen.blit(beam_img, beam_img.get_rect(center=(bx, HEIGHT - 95)))

            if burst is not None:
                self.screen.blit(
                    burst, burst.get_rect(center=(int(ult["x"]), int(ult["y"])))
                )

    def draw_ultimate_charge_ring(self, state):
        """Hien vong nap 1.5s quanh tau khi du 100% Ultimate va dang giu tay phai."""
        if state.ultimate_energy < 100.0 or state.ultimate_hold_ms <= 0:
            return
        ratio = min(1.0, state.ultimate_hold_ms / max(1, state.ultimate_hold_target_ms))
        cx, cy = state.player.center
        rect = pygame.Rect(cx - 56, cy - 56, 112, 112)
        pygame.draw.circle(self.screen, (60, 45, 95), (cx, cy), 56, 3)
        end_angle = math.pi / 2 + ratio * math.pi * 2
        pygame.draw.arc(self.screen, YELLOW, rect, math.pi / 2, end_angle, 5)
        self.draw_center(
            f"ULTIMATE {int(ratio * 100)}%", cy - 68, YELLOW, self.tiny_bold, center_x=cx
        )

    def ve_bang_ky_nang(self, state):
        """Ve bang 7 ky nang tay phai (co bieu tuong, sang khi san sang, hoi chieu & % Ultimate)."""
        panel_w = 208
        panel_x = WIDTH - panel_w - 10
        start_y = 186 if state.webcam_corner == "top_right" else 10

        self.draw_text("KỸ NĂNG (TAY PHẢI)", panel_x + 4, start_y, CYAN, self.tiny_bold)
        cur_y = start_y + 17

        skill_rows = [
            ("laser", "LASER KÉP [SPC]", "buff_triple_shot", CYAN),
            ("shield", "KHIÊN [C]", "buff_shield", CYAN),
            ("missile", "TÊN LỬA [X]", "buff_rocket_icon", ORANGE),
            ("lightning", "SÉT NĂNG LƯỢNG [E]", "lightning_effect", BLUE),
            ("space_bomb", "BOM KHÔNG GIAN [Q]", "vortex_1", PURPLE),
            ("teleport", "DỊCH CHUYỂN [F]", "buff_speed", GREEN),
        ]

        card_h = 30
        ticks = pygame.time.get_ticks()

        for key, label, icon_name, accent in skill_rows:
            card = pygame.Rect(panel_x, cur_y, panel_w, card_h)
            bg = pygame.Surface((panel_w, card_h), pygame.SRCALPHA)

            sk = state.skills[key]
            active_ms = sk["active_ms"]
            cd_ms = sk["cd_ms"]
            dur_ms = sk["duration_ms"]
            total_cd = max(1, state.get_skill_cooldown_ms(key))

            is_active = (key == "laser" and state.laser_firing) or (active_ms > 0)
            on_cooldown = (cd_ms > 0) and (active_ms <= 0)
            is_ready = (not on_cooldown) and (not is_active)

            if is_active:
                bg.fill((24, 54, 96, 230))
                border = YELLOW if key == "laser" else accent
            elif is_ready:
                # Sang len ro rang khi ky nang san sang
                bg.fill((18, 36, 68, 220))
                border = accent
            else:
                # Toi mau khi dang hoi chieu
                bg.fill((12, 14, 28, 210))
                border = (65, 70, 96)

            self.screen.blit(bg, card.topleft)
            pygame.draw.rect(
                self.screen, border, card, 2 if (is_ready or is_active) else 1, border_radius=6
            )

            # Vong sang nho phia sau bieu tuong khi ky nang san sang
            icon_center = (card.x + 15, card.centery)
            if is_ready or is_active:
                glow = pygame.Surface((26, 26), pygame.SRCALPHA)
                pygame.draw.circle(glow, (*accent, 85), (13, 13), 12)
                self.screen.blit(glow, glow.get_rect(center=icon_center))

            self.draw_buff_icon(
                icon_name, icon_center, 20, MUTED if on_cooldown else accent
            )
            title_col = MUTED if on_cooldown else WHITE
            self.draw_text(label, card.x + 30, card.y + 1, title_col, self.tiny_bold)

            bar_x = card.x + 30
            bar_y = card.y + 17
            bar_w = panel_w - 78
            bar_h = 8

            if active_ms > 0 and dur_ms > 0:
                ratio = max(0.0, min(1.0, active_ms / dur_ms))
                pygame.draw.rect(self.screen, (28, 34, 62), (bar_x, bar_y, bar_w, bar_h), border_radius=3)
                pygame.draw.rect(self.screen, accent, (bar_x, bar_y, int(bar_w * ratio), bar_h), border_radius=3)
                self.draw_text(f"{active_ms / 1000.0:.1f}s", bar_x + bar_w + 5, card.y + 13, YELLOW, self.tiny_bold)
            elif on_cooldown:
                ratio = max(0.0, min(1.0, cd_ms / total_cd))
                pygame.draw.rect(self.screen, (24, 26, 42), (bar_x, bar_y, bar_w, bar_h), border_radius=3)
                pygame.draw.rect(self.screen, (120, 132, 168), (bar_x, bar_y, int(bar_w * ratio), bar_h), border_radius=3)
                self.draw_text(f"{cd_ms / 1000.0:.1f}s", bar_x + bar_w + 5, card.y + 13, MUTED, self.tiny_font)
            else:
                st = "ĐANG BẮN" if (key == "laser" and state.laser_firing) else "SẴN SÀNG"
                self.draw_text(st, bar_x, card.y + 14, GREEN if st == "SẴN SÀNG" else CYAN, self.tiny_font)

            cur_y += card_h + 3

        # ---- THE ULTIMATE: HUY DIET THIEN HA (hien thi % nang luong 0..100%) ----
        ult_h = 38
        ult_card = pygame.Rect(panel_x, cur_y, panel_w, ult_h)
        ult_ready = state.ultimate_energy >= 100.0
        ult_bg = pygame.Surface((panel_w, ult_h), pygame.SRCALPHA)
        if ult_ready:
            flash = (ticks // 220) % 2 == 0
            ult_bg.fill((58, 36, 98, 235) if flash else (40, 26, 76, 230))
            ult_border = YELLOW if flash else CYAN
        else:
            ult_bg.fill((18, 16, 42, 215))
            ult_border = PURPLE

        self.screen.blit(ult_bg, ult_card.topleft)
        pygame.draw.rect(
            self.screen, ult_border, ult_card, 2 if ult_ready else 1, border_radius=7
        )

        ult_icon_c = (ult_card.x + 17, ult_card.centery)
        if ult_ready:
            glow = pygame.Surface((30, 30), pygame.SRCALPHA)
            pygame.draw.circle(glow, (255, 225, 70, 120), (15, 15), 14)
            self.screen.blit(glow, glow.get_rect(center=ult_icon_c))
        self.draw_buff_icon("energy_burst", ult_icon_c, 22, YELLOW if ult_ready else PURPLE)

        pct = int(min(100, state.ultimate_energy))
        ult_title = "ULTIMATE [R] - SẴN SÀNG!" if ult_ready else "ULTIMATE: HỦY DIỆT"
        self.draw_text(
            ult_title, ult_card.x + 34, ult_card.y + 3, YELLOW if ult_ready else WHITE, self.tiny_bold
        )

        bar_x = ult_card.x + 34
        bar_y = ult_card.y + 21
        bar_w = panel_w - 84
        bar_h = 10
        pygame.draw.rect(self.screen, (30, 22, 58), (bar_x, bar_y, bar_w, bar_h), border_radius=4)
        fill_col = YELLOW if ult_ready else PURPLE
        pygame.draw.rect(
            self.screen, fill_col, (bar_x, bar_y, int(bar_w * (pct / 100.0)), bar_h), border_radius=4
        )
        pygame.draw.rect(self.screen, WHITE, (bar_x, bar_y, bar_w, bar_h), 1, border_radius=4)
        self.draw_text(f"{pct}%", bar_x + bar_w + 5, ult_card.y + 18, YELLOW if ult_ready else CYAN, self.tiny_bold)

        return cur_y + ult_h + 4

    def draw_active_buffs(self, state, start_y=None):
        """Khu vuc goc phai man hinh (duoi bang ky nang) hien thi cac buff dang hoat dong."""
        if not state.active_buffs:
            return

        panel_w = 204
        panel_x = WIDTH - panel_w - 12
        if start_y is None:
            start_y = 186 if state.webcam_corner == "top_right" else 14

        max_bottom = (HEIGHT - 198) if state.webcam_corner == "bottom_right" else (HEIGHT - 36)
        if start_y + 52 > max_bottom:
            return

        self.draw_text("BUFF ĐANG HOẠT ĐỘNG", panel_x + 4, start_y, YELLOW, self.tiny_bold)
        cur_y = start_y + 18

        for buff_id, entry in state.active_buffs.items():
            spec = BUFF_DEFINITIONS.get(buff_id)
            if spec is None:
                continue

            card_h = 40
            if cur_y + card_h > max_bottom:
                break

            card = pygame.Rect(panel_x, cur_y, panel_w, card_h)
            bg = pygame.Surface((panel_w, card_h), pygame.SRCALPHA)
            bg.fill((12, 18, 44, 205))
            self.screen.blit(bg, card.topleft)
            pygame.draw.rect(self.screen, spec["color"], card, 2, border_radius=8)

            self.draw_buff_icon(
                spec["icon"],
                (card.x + 20, card.centery),
                max_size=24,
                fallback_color=spec["color"],
            )

            stacks = entry.get("stacks", 1)
            title = spec["name"] if stacks <= 1 else f"{spec['name']} x{stacks}"
            self.draw_text(title, card.x + 38, card.y + 3, WHITE, self.tiny_bold)

            rem_ms = entry.get("remaining_ms")
            dur_ms = entry.get("duration_ms")
            bar_x = card.x + 38
            bar_y = card.y + 23
            bar_w = panel_w - 84
            bar_h = 10

            if rem_ms is not None and dur_ms:
                sec = max(0.0, rem_ms / 1000.0)
                ratio = max(0.0, min(1.0, rem_ms / dur_ms))
                pygame.draw.rect(
                    self.screen, (32, 36, 65), (bar_x, bar_y, bar_w, bar_h), border_radius=4
                )
                fill_w = int(bar_w * ratio)
                if fill_w > 0:
                    pygame.draw.rect(
                        self.screen,
                        spec["color"],
                        (bar_x, bar_y, fill_w, bar_h),
                        border_radius=4,
                    )
                pygame.draw.rect(
                    self.screen, WHITE, (bar_x, bar_y, bar_w, bar_h), 1, border_radius=4
                )
                time_img = self.tiny_bold.render(f"{sec:.1f}s", True, YELLOW)
                self.screen.blit(time_img, (bar_x + bar_w + 6, card.y + 20))
            else:
                self.draw_text("Hiệu lực: Hết màn", bar_x, bar_y - 2, YELLOW, self.tiny_font)

            cur_y += card_h + 5

    # -------------------- VE CAC MAN HINH GAME --------------------
    def draw_home(self, state, mouse_pos=None):
        self.draw_center("CHIẾN BINH KHÔNG GIAN", 148, CYAN, self.title_font)
        self.draw_center(
            "GAME HÀNH ĐỘNG ĐIỀU KHIỂN BẰNG CỬ CHỈ TAY",
            205,
            WHITE,
            self.small_font,
        )

        hero = self.sprites.get("player_ship")
        if hero is not None:
            self.screen.blit(hero, hero.get_rect(center=(WIDTH // 2, 278)))

        mp = mouse_pos or (-1, -1)
        self.draw_button(HOME_PLAY_BUTTON, "BẮT ĐẦU", hovered=HOME_PLAY_BUTTON.collidepoint(mp))
        self.draw_button(HOME_STAGE_BUTTON, "CHỌN MÀN CHƠI", hovered=HOME_STAGE_BUTTON.collidepoint(mp))
        self.draw_button(HOME_INTRO_BUTTON, "GIỚI THIỆU", hovered=HOME_INTRO_BUTTON.collidepoint(mp))
        self.draw_button(HOME_EXIT_BUTTON, "THOÁT GAME", hovered=HOME_EXIT_BUTTON.collidepoint(mp))

        # Hien thi tien trinh da luu
        self.draw_text(f"LEVEL {state.level}", 24, 20, YELLOW)
        self.draw_text(
            f"EXP: {state.xp}/{state.xp_to_next}", 24, 48, PURPLE, self.small_bold
        )
        self.draw_text(
            f"MÀN ĐÃ MỞ KHÓA: {state.unlocked_stage}/3", 24, 72, GREEN, self.small_bold
        )
        self.draw_text(
            f"MÁU TỐI ĐA: {state.player_max_hp} HP | ĐIỂM: {state.score}",
            24,
            96,
            CYAN,
            self.small_font,
        )
        self.draw_text(
            "ENTER: Chọn màn | F11: Toàn màn hình | +/-: Phóng to/thu nhỏ | ESC: Thoát",
            24,
            HEIGHT - 34,
            MUTED,
            self.small_font,
        )

    def draw_stage_select(self, state, mouse_pos=None):
        self.draw_center("CHỌN MÀN CHƠI", 145, CYAN)
        self.draw_center(
            "Tất cả các màn đều đã mở sẵn — chọn bất kỳ màn nào để chơi ngay!",
            205,
            WHITE,
            self.small_font,
        )

        mp = mouse_pos or (-1, -1)
        for number, rect in STAGE_BUTTONS.items():
            hovered = rect.collidepoint(mp)
            color = (34, 110, 145) if hovered else (24, 85, 105)
            border = YELLOW if hovered else CYAN
            pygame.draw.rect(self.screen, color, rect, border_radius=14)
            pygame.draw.rect(self.screen, border, rect, 3, border_radius=14)

            self.draw_center(
                f"MÀN {number}",
                rect.y + 44,
                WHITE,
                self.font,
                center_x=rect.centerx,
            )
            self.draw_center(
                STAGE_NAMES[number],
                rect.y + 82,
                YELLOW,
                self.small_bold,
                center_x=rect.centerx,
            )

            cfg = STAGE_CONFIG[number]
            if not cfg["has_boss"]:
                desc = f"Hạ {cfg['target_kills']} quái ({cfg['waves']} Wave)"
            else:
                desc = f"Hạ {cfg['target_kills']} quái + Boss"

            self.draw_center(
                desc,
                rect.y + 114,
                WHITE,
                self.tiny_font,
                center_x=rect.centerx,
            )
            self.draw_center(
                f"Độ khó: {cfg['difficulty']}",
                rect.y + 136,
                CYAN,
                self.tiny_font,
                center_x=rect.centerx,
            )
            self.draw_center(
                "SẴN SÀNG CHƠI",
                rect.y + 166,
                GREEN,
                self.small_bold,
                center_x=rect.centerx,
            )

        self.draw_button(BACK_BUTTON, "QUAY LẠI", hovered=BACK_BUTTON.collidepoint(mp))
        self.draw_text(
            f"LEVEL {state.level} ({state.xp}/{state.xp_to_next} EXP)",
            25,
            HEIGHT - 40,
            YELLOW,
            self.small_bold,
        )

    def draw_playing(self, state, hand_ctrl):
        target_kills = STAGE_TARGETS[state.selected_stage]

        for enemy in state.enemies:
            self.draw_enemy(enemy)

        for meteor in state.meteors:
            pygame.draw.circle(
                self.screen, (145, 90, 65), meteor["rect"].center, meteor["size"] // 2
            )
            pygame.draw.circle(
                self.screen,
                (205, 135, 90),
                meteor["rect"].center,
                meteor["size"] // 2,
                3,
            )

        self.draw_buff_drops(state)

        ticks = pygame.time.get_ticks()
        laser_img = self.sprites.get_anim_frame("laser_blue", 3, ticks, interval_ms=70)
        for bullet in state.bullets:
            if laser_img is not None:
                self.screen.blit(laser_img, laser_img.get_rect(center=bullet["rect"].center))
            else:
                pygame.draw.rect(self.screen, CYAN, bullet["rect"])

        missile_img = self.sprites.get_anim_frame("missile_large", 3, ticks, interval_ms=75)
        for rocket in state.rockets:
            rrect = rocket["rect"]
            if missile_img is not None:
                angle = math.degrees(math.atan2(-rocket["vx"], -rocket["vy"]))
                rot_img = pygame.transform.rotate(missile_img, angle)
                self.screen.blit(rot_img, rot_img.get_rect(center=rrect.center))
            else:
                pygame.draw.rect(self.screen, RED, rrect)

        for enemy_bullet in state.enemy_bullets:
            rect = enemy_bullet["rect"]
            b_img = self.sprites.get(enemy_bullet.get("sprite", "laser_red"))
            if b_img is not None:
                self.screen.blit(b_img, b_img.get_rect(center=rect.center))
            else:
                pygame.draw.rect(self.screen, enemy_bullet["color"], rect, border_radius=3)

        if state.boss is not None:
            self.draw_boss(state)
            phase_colors = {1: RED, 2: ORANGE, 3: PURPLE}
            bar_col = phase_colors.get(state.boss_phase, RED)
            self.draw_bar(470, 14, 240, 18, state.boss_hp, state.boss_max_hp, bar_col)
            self.draw_text(
                f"DARK EMPEROR [P{state.boss_phase}]", 306, 13, bar_col, self.small_bold
            )
            self.draw_text(
                f"{int(max(0, state.boss_hp))}/{int(state.boss_max_hp)}",
                716,
                15,
                WHITE,
                self.tiny_bold,
            )

        self.draw_ultimate_effects(state)
        self.draw_energy_blasts(state)
        self.draw_teleport_effects(state)
        self.draw_lightning_bolts(state)
        self.draw_player(state)
        self.draw_ultimate_charge_ring(state)
        self.draw_particles(state)

        # HUD goc tren trai (Man, Wave, da diet/tong, con lai, dang xuat hien, Mau, EXP)
        cfg = state.get_stage_cfg()
        remaining_stage = max(0, target_kills - state.stage_kills)
        alive_now = len(state.enemies)
        self.draw_text(
            f"ĐIỂM: {state.score}   |   MÀN {state.selected_stage} - WAVE {state.current_wave}/{state.total_waves}",
            16,
            10,
            WHITE,
            self.small_bold,
        )
        self.draw_text(
            f"QUÁI ĐÃ TIÊU DIỆT: {state.stage_kills}/{target_kills}  |  CÒN LẠI: {remaining_stage}",
            16,
            34,
            CYAN,
            self.tiny_bold,
        )
        self.draw_text(
            f"ĐANG XUẤT HIỆN: {alive_now}/{cfg['max_alive']}  |  WAVE: {state.wave_kills}/{state.wave_target}",
            16,
            54,
            YELLOW,
            self.tiny_font,
        )
        self.draw_hp_and_exp(state)

        # Thong bao WAVE COMPLETED (nghi 3 giay giua cac Wave)
        if state.wave_clear_timer_ms > 0:
            sec = max(0.1, state.wave_clear_timer_ms / 1000.0)
            box = pygame.Rect(WIDTH // 2 - 230, 260, 460, 108)
            bg = pygame.Surface((box.width, box.height), pygame.SRCALPHA)
            bg.fill((12, 24, 58, 225))
            self.screen.blit(bg, box.topleft)
            pygame.draw.rect(self.screen, GREEN, box, 3, border_radius=14)
            self.draw_center(
                f"WAVE {state.current_wave} COMPLETED!", 298, GREEN, self.big_font
            )
            self.draw_center(
                f"Wave {state.current_wave + 1}/{state.total_waves} bắt đầu sau: {sec:.1f}s",
                342,
                YELLOW,
                self.small_bold,
            )

        # Thong bao BOSS WARNING truoc khi Boss man 3 xuat hien
        elif state.boss_warning_timer_ms > 0:
            sec = max(0.1, state.boss_warning_timer_ms / 1000.0)
            flash = (ticks // 220) % 2 == 0
            border_col = RED if flash else YELLOW
            box = pygame.Rect(WIDTH // 2 - 260, 250, 520, 122)
            bg = pygame.Surface((box.width, box.height), pygame.SRCALPHA)
            bg.fill((45, 8, 18, 232))
            self.screen.blit(bg, box.topleft)
            pygame.draw.rect(self.screen, border_col, box, 4, border_radius=14)
            self.draw_center("!!! BOSS WARNING !!!", 292, border_col, self.big_font)
            self.draw_center(
                f"DARK EMPEROR ĐANG TIẾN VÀO SAU {sec:.1f}s!",
                342,
                WHITE,
                self.small_bold,
            )

        # Thong bao noi bat khi nhat buff hoac kich hoat ky nang
        if state.pickup_banner_timer > 0 and state.pickup_banner_text:
            banner_y = 60 if state.boss is not None else 24
            msg_img = self.small_bold.render(
                state.pickup_banner_text, True, state.pickup_banner_color
            )
            pad_w = msg_img.get_width() + 26
            box = pygame.Rect(WIDTH // 2 - pad_w // 2, banner_y - 14, pad_w, 28)
            bg = pygame.Surface((box.width, box.height), pygame.SRCALPHA)
            bg.fill((12, 18, 48, 215))
            self.screen.blit(bg, box.topleft)
            pygame.draw.rect(self.screen, state.pickup_banner_color, box, 2, border_radius=8)
            self.screen.blit(msg_img, msg_img.get_rect(center=box.center))

        # Bang 5 ky nang tay phai & bang buff dang hoat dong o goc phai
        next_y = self.ve_bang_ky_nang(state)
        self.draw_active_buffs(state, start_y=next_y + 6)

        # Khung webcam o goc chon
        self.draw_webcam_widget(state, hand_ctrl)

        self.draw_text(
            "TRÁI: DI CHUYỂN (WASD) | PHẢI: 5=LASER(SPC) NẮM=KHIÊN(C) CHỤM=TÊN LỬA(X) 3=SÉT(E) 4=BOM(Q) VUỐT=DỊCH CHUYỂN(F) GIỮ=ULT(R) | V:CAM",
            8,
            HEIGHT - 23,
            WHITE,
            self.tiny_font,
        )

    def draw_webcam_widget(self, state, hand_ctrl):
        cam_rect = state.get_webcam_rect()

        if not hand_ctrl.camera_ok:
            right_text = "KHÔNG CÓ WEBCAM"
            right_color = YELLOW
            left_text = "Dùng bàn phím"
            left_color = MUTED
        else:
            left_text = "L: OK" if hand_ctrl.left_found else "L: --"
            left_color = CYAN if hand_ctrl.left_found else MUTED
            right_text = f"R: {hand_ctrl.gesture_text}" if hand_ctrl.right_found else "R: --"
            right_color = RED if hand_ctrl.right_found else MUTED

        if cam_rect is None:
            badge = f"CAM ẨN ([V] Hiện) | {left_text} | {right_text}"
            img = self.tiny_font.render(badge, True, CYAN)
            self.screen.blit(img, (WIDTH - img.get_width() - 16, HEIGHT - 50))
            return

        # Hien thi trang thai LEFT HAND (xanh) va RIGHT HAND (do) ngay tren khung cam
        label_y = max(4, cam_rect.y - 34)
        self.draw_text(left_text, cam_rect.x, label_y, left_color, self.tiny_bold)
        self.draw_text(right_text, cam_rect.x, label_y + 15, right_color, self.tiny_bold)

        if hand_ctrl.webcam_surface is not None:
            self.screen.blit(hand_ctrl.webcam_surface, cam_rect.topleft)
        else:
            pygame.draw.rect(self.screen, PANEL, cam_rect)
            self.draw_center(
                "DÙNG BÀN PHÍM",
                cam_rect.centery,
                YELLOW,
                self.tiny_font,
                center_x=cam_rect.centerx,
            )

        pygame.draw.rect(self.screen, CYAN, cam_rect, 2)
        hint_img = self.tiny_font.render("[V] Đổi góc", True, WHITE)
        hint_bg = pygame.Rect(
            cam_rect.right - hint_img.get_width() - 8,
            cam_rect.bottom - hint_img.get_height() - 4,
            hint_img.get_width() + 6,
            hint_img.get_height() + 2,
        )
        pygame.draw.rect(self.screen, (10, 14, 34), hint_bg)
        self.screen.blit(hint_img, (hint_bg.x + 3, hint_bg.y + 1))

    def draw_level_up(self, state, hand_ctrl, mouse_pos=None):
        """
        Ve bang chon 3 buff ngau nhien khi len cap:
        - Chi dung TAY TRAI gio 1, 2 hoac 3 ngon (giu 0.6s) de chon, van giu chuot & phim 1/2/3 du phong.
        - Lam sang the theo so ngon tay trai, hien thanh tien trinh 0.6s va camera preview nho o goc.
        """
        self.draw_playing(state, hand_ctrl)
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((4, 8, 26, 208))
        self.screen.blit(overlay, (0, 0))

        # Khung bang trung tam (de gon phia tren khung webcam goc duoi phai)
        modal = pygame.Rect(70, 36, WIDTH - 140, 496)
        pygame.draw.rect(self.screen, (14, 20, 52), modal, border_radius=18)
        ticks = pygame.time.get_ticks()
        glow_border = YELLOW if (ticks // 280) % 2 == 0 else CYAN
        pygame.draw.rect(self.screen, glow_border, modal, 3, border_radius=18)

        # Tieu de & huong dan tay trai
        self.draw_center("LEVEL UP - CHỌN NÂNG CẤP", 76, YELLOW, self.big_font)
        self.draw_center(
            "TAY TRÁI - GIƠ 1, 2 HOẶC 3 NGÓN ĐỂ CHỌN",
            118,
            CYAN,
            self.font,
        )
        self.draw_center(
            f"ĐẠT LEVEL {state.level} • Dự phòng: Nhấp chuột hoặc nhấn phím 1, 2, 3",
            150,
            MUTED,
            self.small_font,
        )

        left_found = bool(getattr(hand_ctrl, "left_found", False))
        left_fingers = int(getattr(hand_ctrl, "left_fingers", 0))
        left_progress = float(getattr(hand_ctrl, "left_hold_progress", 0.0))
        left_hold_ms = int(getattr(hand_ctrl, "left_hold_ms", 0))
        left_locked = bool(getattr(hand_ctrl, "left_level_locked", False))

        mp = mouse_pos or (-1, -1)
        for slot_num in (1, 2, 3):
            idx = slot_num - 1
            if idx >= len(state.level_up_choices):
                continue

            buff_id = state.level_up_choices[idx]
            spec = BUFF_DEFINITIONS[buff_id]
            base_rect = LEVEL_UP_CARD_RECTS[slot_num]
            hand_selected = left_found and (not left_locked) and (left_fingers == slot_num)
            hovered = base_rect.collidepoint(mp) or hand_selected
            card = base_rect.move(0, -7) if hovered else base_rect

            card_bg = (30, 50, 108) if hovered else (19, 28, 68)
            border_color = YELLOW if hovered else spec["color"]
            border_w = 4 if hovered else 2

            if hovered:
                glow = pygame.Surface((card.width + 16, card.height + 16), pygame.SRCALPHA)
                pygame.draw.rect(
                    glow,
                    (*(YELLOW if hand_selected else spec["color"]), 80),
                    glow.get_rect(),
                    border_radius=18,
                )
                self.screen.blit(glow, (card.x - 8, card.y - 8))

            pygame.draw.rect(self.screen, card_bg, card, border_radius=14)
            pygame.draw.rect(self.screen, border_color, card, border_w, border_radius=14)

            # Huy hieu so the [1], [2], [3]
            badge = pygame.Rect(card.x + 12, card.y + 12, 30, 24)
            pygame.draw.rect(self.screen, YELLOW if hand_selected else spec["color"], badge, border_radius=6)
            self.draw_center(
                str(slot_num), badge.centery, BLACK, self.small_bold, center_x=badge.centerx
            )

            if hand_selected:
                self.draw_text(
                    f"TAY TRÁI: {slot_num} NGÓN",
                    card.x + 48,
                    card.y + 16,
                    YELLOW,
                    self.tiny_bold,
                )

            # Icon buff
            icon_center = (card.centerx, card.y + 66)
            halo = pygame.Surface((80, 80), pygame.SRCALPHA)
            pygame.draw.circle(halo, (*spec["color"], 55), (40, 40), 37)
            pygame.draw.circle(halo, (*spec["color"], 150), (40, 40), 35, 2)
            self.screen.blit(halo, halo.get_rect(center=icon_center))
            self.draw_buff_icon(
                spec["icon"], icon_center, max_size=52, fallback_color=spec["color"]
            )

            self.draw_center(
                spec["name"],
                card.y + 122,
                YELLOW if hovered else WHITE,
                self.small_bold,
                center_x=card.centerx,
            )
            self.draw_center(
                spec["desc"],
                card.y + 150,
                WHITE,
                self.tiny_font,
                center_x=card.centerx,
            )

            current_stacks = state.get_buff_stacks(buff_id)
            stat_text = get_buff_stat_preview(buff_id, current_stacks)
            self.draw_center(
                stat_text,
                card.y + 176,
                GREEN,
                self.tiny_bold,
                center_x=card.centerx,
            )
            self.draw_center(
                spec["duration_text"],
                card.y + 200,
                CYAN,
                self.tiny_font,
                center_x=card.centerx,
            )

            # Thanh tien trinh 0.6s ngay trong the dang duoc chon bang tay trai
            if hand_selected and left_progress > 0:
                p_rect = pygame.Rect(card.x + 22, card.bottom - 56, card.width - 44, 12)
                pygame.draw.rect(self.screen, (24, 30, 58), p_rect, border_radius=5)
                fill_w = int(p_rect.width * min(1.0, left_progress))
                if fill_w > 0:
                    pygame.draw.rect(
                        self.screen,
                        GREEN if left_progress >= 0.7 else YELLOW,
                        (p_rect.x, p_rect.y, fill_w, p_rect.height),
                        border_radius=5,
                    )
                pygame.draw.rect(self.screen, WHITE, p_rect, 1, border_radius=5)

            btn = pygame.Rect(card.x + 34, card.bottom - 38, card.width - 68, 28)
            btn_fill = YELLOW if hand_selected else (spec["color"] if hovered else (32, 65, 115))
            pygame.draw.rect(self.screen, btn_fill, btn, border_radius=8)
            pygame.draw.rect(self.screen, WHITE, btn, 1, border_radius=8)
            self.draw_center(
                f"[{slot_num}] CHỌN",
                btn.centery,
                BLACK if hovered else WHITE,
                self.tiny_bold,
                center_x=btn.centerx,
            )

        # Thanh trang thai nhan dien tay trai & thanh tien trinh xac nhan 0.6 giay
        status_y = 478
        if not left_found:
            self.draw_center(
                "CHƯA PHÁT HIỆN TAY TRÁI (Đưa tay trái vào camera hoặc dùng chuột / phím 1, 2, 3)",
                status_y + 14,
                ORANGE,
                self.small_bold,
            )
        elif left_locked:
            self.draw_center(
                "HÃY HẠ TAY TRÁI XUỐNG RỒI GIƠ LẠI 1, 2 HOẶC 3 NGÓN ĐỂ CHỌN TIẾP",
                status_y + 14,
                CYAN,
                self.small_bold,
            )
        elif left_fingers in (1, 2, 3):
            hold_sec = min(0.6, left_hold_ms / 1000.0)
            self.draw_center(
                f"ĐANG NHẬN DIỆN: {left_fingers} NGÓN (THẺ {left_fingers}) • GIỮ XÁC NHẬN: {hold_sec:.2f}s / 0.60s",
                status_y,
                YELLOW,
                self.small_bold,
            )
            bar_w = 380
            bar_x = WIDTH // 2 - bar_w // 2
            self.draw_bar(bar_x, status_y + 20, bar_w, 16, left_hold_ms, 600, GREEN)
        else:
            self.draw_center(
                "SỐ NGÓN TAY TRÁI HỢP LỆ: 0 • Giơ 1, 2 hoặc 3 ngón (trỏ / giữa / áp út)",
                status_y + 14,
                WHITE,
                self.small_font,
            )

        # Camera preview nho o goc duoi phai (hien thi truc tiep khung xuong tay trai)
        cam_w, cam_h = 160, 120
        cam_rect = pygame.Rect(WIDTH - cam_w - 14, HEIGHT - cam_h - 12, cam_w, cam_h)
        self.draw_text("CAMERA TAY TRÁI", cam_rect.x, cam_rect.y - 18, CYAN, self.tiny_bold)
        if getattr(hand_ctrl, "webcam_surface", None) is not None:
            cam_small = pygame.transform.smoothscale(hand_ctrl.webcam_surface, (cam_w, cam_h))
            self.screen.blit(cam_small, cam_rect.topleft)
        else:
            pygame.draw.rect(self.screen, PANEL, cam_rect)
            self.draw_center(
                "KHÔNG CÓ CAM",
                cam_rect.centery,
                YELLOW,
                self.tiny_font,
                center_x=cam_rect.centerx,
            )
        pygame.draw.rect(self.screen, CYAN if left_found else ORANGE, cam_rect, 2)

    def draw_paused(self):
        self.draw_center("TẠM DỪNG", 270, YELLOW)
        self.draw_center("Nhấn P hoặc click chuột để tiếp tục", 335, WHITE, self.font)
        self.draw_center("Nhấn ESC để về trang chủ (tự động lưu tiến trình)", 380, MUTED, self.small_font)

    def draw_stage_clear(self, state):
        self.draw_center(f"HOÀN THÀNH MÀN {state.selected_stage}", 240, GREEN)
        self.draw_center(
            f"Bạn đã tiêu diệt đủ {STAGE_TARGETS[state.selected_stage]} quái!",
            302,
            WHITE,
            self.font,
        )
        next_stage = state.selected_stage + 1
        if next_stage <= 3:
            sub = f"Tiến trình đã lưu • Sẵn sàng chuyển sang Màn {next_stage}!"
            hint = f"Nhấn ENTER hoặc click để chuyển sang Màn {next_stage}"
        else:
            sub = "Tiến trình đã được lưu!"
            hint = "Nhấn ENTER hoặc click để quay lại chọn màn"
        self.draw_center(sub, 352, YELLOW, self.small_bold)
        self.draw_center(hint, 418, WHITE, self.small_font)

    def draw_game_over(self, state):
        self.draw_center("GAME OVER", 250, RED)
        self.draw_center(
            f"Điểm: {state.score} | LEVEL {state.level}", 315, WHITE, self.font
        )
        self.draw_center(
            "Nhấn ENTER hoặc click để chọn màn chơi lại", 380, YELLOW, self.small_font
        )

    def draw_victory(self, state, mouse_pos=None):
        self.draw_center("VICTORY - CHIẾN THẮNG!", 210, GREEN, self.title_font)
        self.draw_center("BẠN ĐÃ HẠ GỤC DARK EMPEROR!", 282, YELLOW, self.font)
        self.draw_center(
            f"Tổng điểm: {state.score} | LEVEL {state.level} | Đã diệt: {state.stage_kills} quái + Boss",
            335,
            WHITE,
            self.small_bold,
        )
        mp = mouse_pos or (-1, -1)
        self.draw_button(
            VICTORY_HOME_BUTTON,
            "VỀ TRANG CHỦ",
            hovered=VICTORY_HOME_BUTTON.collidepoint(mp),
        )
        self.draw_center(
            "Nhấn ESC hoặc nút trên để về trang chủ | Nhấn ENTER để chọn màn",
            540,
            MUTED,
            self.small_font,
        )

    def render(self, state, hand_ctrl, mouse_pos=None):
        """Ve khung hinh hien tai dua tren trang thai game."""
        self.draw_background(state)

        if state.game_state == "home":
            self.draw_home(state, mouse_pos)
        elif state.game_state == "story":
            draw_story(self, state, hand_ctrl, mouse_pos)
        elif state.game_state == "intro_menu":
            draw_intro_menu(self, state, mouse_pos)
        elif state.game_state == "intro_how_to_play":
            draw_how_to_play(self, state, mouse_pos)
        elif state.game_state == "intro_buffs":
            draw_buff_info(self, state, mouse_pos)
        elif state.game_state == "intro_enemies":
            draw_enemy_info(self, state, mouse_pos)
        elif state.game_state == "intro_boss":
            draw_boss_info(self, state, mouse_pos)
        elif state.game_state == "stage_select":
            self.draw_stage_select(state, mouse_pos)
        elif state.game_state == "playing":
            self.draw_playing(state, hand_ctrl)
        elif state.game_state == "level_up":
            self.draw_level_up(state, hand_ctrl, mouse_pos)
        elif state.game_state == "paused":
            self.draw_paused()
        elif state.game_state == "stage_clear":
            self.draw_stage_clear(state)
        elif state.game_state == "game_over":
            self.draw_game_over(state)
        elif state.game_state == "victory":
            self.draw_victory(state, mouse_pos)


def ve_bang_ky_nang(renderer, state):
    """Ham tien ich ve bang 5 ky nang tay phai."""
    return renderer.ve_bang_ky_nang(state)
