"""
He thong ve giao dien Sci-Fi 3 khu vuc can doi (1360x760) cho
ALIEN HUNTER - ABANDONED SPACE STATION:
- BEN TRAI (276px) : Minimap thoi gian thuc (toan bo ban do + chu thich) + Trang thai MediaPipe + Nut Scanner/Medkit
- O GIUA (808px)   : Khu vuc gameplay thuc te (khong bi bang nhiem vu che), thanh HP gon, Webcam goc duoi phai gameplay
- BEN PHAI (276px) : Bang nhiem vu, tien do hoan thanh man, kho 7 vat pham & danh sach 4 phi hanh doan
"""

import math
import pygame

from game.config import (
    AUDIO_MUTE_BUTTON,
    AUDIO_VOL_DOWN_BUTTON,
    AUDIO_VOL_UP_BUTTON,
    BACK_BUTTON,
    BLACK,
    BLUE,
    CYAN,
    EASY_MODE_CONFIG,
    GAME_OVER_MENU_BUTTON,
    GAME_OVER_RETRY_BUTTON,
    GOLD,
    GREEN,
    HEIGHT,
    HOME_CREW_BUTTON,
    HOME_EXIT_BUTTON,
    HOME_INTRO_BUTTON,
    HOME_PLAY_BUTTON,
    HOME_STAGE_BUTTON,
    HUD_MEDKIT_BUTTON,
    HUD_SCANNER_BUTTON,
    LEFT_PANEL_RECT,
    LOW_FX_BUTTON,
    MAP_BUTTONS,
    METAL_DARK,
    MISSION_CONTINUE_BUTTON,
    MISSION_HOME_BUTTON,
    MUTED,
    ORANGE,
    PANEL,
    PLAY_VIEWPORT,
    PURPLE,
    RED,
    RIGHT_PANEL_RECT,
    SCANNER_CLOSE_BUTTON,
    SCANNER_CONFIRM_BUTTON,
    SCANNER_RETRY_BUTTON,
    VICTORY_HOME_BUTTON,
    WHITE,
    WIDTH,
    YELLOW,
)
from game.intro_views import (
    draw_enemies_and_crew_info,
    draw_how_to_play,
    draw_intro_menu,
    draw_items_info,
    draw_story,
)
from game.items_data import CREW_ORDER, CREW_SPECS, MISSION_ITEM_ORDER, MISSION_ITEMS, MONSTER_SPECS
from game.sprites import SpriteManager
from game.station_maps import MAP_COLS, MAP_META, MAP_ROWS, TILE_SIZE, WORLD_H, WORLD_W


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.sprites = SpriteManager()
        font_name = "Tahoma"
        self.font = pygame.font.SysFont(font_name, 19, bold=True)
        self.small_font = pygame.font.SysFont(font_name, 14)
        self.small_bold = pygame.font.SysFont(font_name, 14, bold=True)
        self.tiny_font = pygame.font.SysFont(font_name, 12)
        self.tiny_bold = pygame.font.SysFont(font_name, 12, bold=True)
        self.big_font = pygame.font.SysFont(font_name, 38, bold=True)
        self.title_font = pygame.font.SysFont(font_name, 48, bold=True)

        # Thanh HP gon tren cung khu vuc gameplay (ban trong suot)
        self._top_combat_bar = pygame.Surface((PLAY_VIEWPORT.width - 20, 42), pygame.SRCALPHA)
        pygame.draw.rect(self._top_combat_bar, (8, 14, 28, 205), (0, 0, PLAY_VIEWPORT.width - 20, 42), border_radius=9)
        pygame.draw.rect(self._top_combat_bar, (56, 232, 255, 160), (0, 0, PLAY_VIEWPORT.width - 20, 42), 1, border_radius=9)

    def draw_text(self, text, x, y, color=WHITE, use_font=None):
        f = use_font or self.font
        img = f.render(str(text), True, color)
        self.screen.blit(img, (x, y))

    def draw_text_fit(self, text, x, y, max_w, color=WHITE, use_font=None):
        f = use_font or self.tiny_font
        s = str(text)
        if f.size(s)[0] > max_w:
            while len(s) > 4 and f.size(s + "...")[0] > max_w:
                s = s[:-1]
            s += "..."
        self.screen.blit(f.render(s, True, color), (x, y))

    def draw_center(self, text, y, color=WHITE, use_font=None, center_x=None):
        f = use_font or self.big_font
        cx = WIDTH // 2 if center_x is None else center_x
        img = f.render(str(text), True, color)
        self.screen.blit(img, img.get_rect(center=(cx, y)))

    def draw_button(self, rect, text, active=True, hovered=False, accent=CYAN):
        if not active:
            fill, border = (24, 28, 42), MUTED
        elif hovered:
            fill, border = (28, 60, 112), YELLOW
        else:
            fill, border = (16, 30, 58), accent
        pygame.draw.rect(self.screen, fill, rect, border_radius=10)
        pygame.draw.rect(self.screen, border, rect, 2, border_radius=10)
        btn_font = self.font
        if btn_font.size(text)[0] > rect.width - 18:
            btn_font = self.small_bold
        if btn_font.size(text)[0] > rect.width - 12:
            btn_font = self.tiny_bold
        img = btn_font.render(text, True, WHITE if active else MUTED)
        self.screen.blit(img, img.get_rect(center=rect.center))

    def draw_bar(self, x, y, width, height, value, maximum, color, bg_color=(18, 24, 42)):
        pygame.draw.rect(self.screen, bg_color, (x, y, width, height), border_radius=5)
        if maximum > 0:
            ratio = max(0.0, min(1.0, float(value) / float(maximum)))
            fw = int(width * ratio)
            if fw > 0:
                pygame.draw.rect(self.screen, color, (x, y, fw, height), border_radius=5)
        pygame.draw.rect(self.screen, CYAN, (x, y, width, height), 1, border_radius=5)

    def draw_icon(self, key, center, max_size=36, fallback_color=CYAN):
        ico = self.sprites.get_icon(key, max_size)
        if ico is not None:
            self.screen.blit(ico, ico.get_rect(center=center))
        else:
            pygame.draw.circle(self.screen, fallback_color, center, max_size // 2)
            pygame.draw.circle(self.screen, WHITE, center, max_size // 2, 1)

    def draw_menu_bg(self, state):
        bg = self.sprites.get_background("bg_home")
        if bg is not None:
            self.screen.blit(bg, (0, 0))
            dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            dim.fill((6, 12, 26, 158))
            self.screen.blit(dim, (0, 0))
        else:
            self.screen.fill(BLACK)
        for sx, sy, sz in state.stars:
            pygame.draw.rect(self.screen, (75, 195, 245), (sx % WIDTH, sy % HEIGHT, sz, sz))

    # ====================================================================
    # 1. KHU VUC GIUA: VE BAN DO TRAM KHONG GIAN THUC TE TRONG PLAY_VIEWPORT
    # ====================================================================
    def _draw_world_in_viewport(self, state):
        smap = state.station_map
        pygame.draw.rect(self.screen, BLACK, PLAY_VIEWPORT)
        if smap is None:
            return

        prev_clip = self.screen.get_clip()
        self.screen.set_clip(PLAY_VIEWPORT)

        # Toa do hien thi = PLAY_VIEWPORT.topleft + (world_pos - camera_pos)
        ox = PLAY_VIEWPORT.x - int(state.cam_x)
        oy = PLAY_VIEWPORT.y - int(state.cam_y)
        # cam_eff de truyen cho BulletManager / EffectManager
        cam_eff_x = int(state.cam_x) - PLAY_VIEWPORT.x
        cam_eff_y = int(state.cam_y) - PLAY_VIEWPORT.y

        floor_tile = self.sprites.get(f"env_floor_{smap.theme}")
        wall_tile = self.sprites.get(f"env_wall_{smap.theme}")
        crate_tile = self.sprites.get("env_obstacle_crate")
        door_locked_tile = self.sprites.get("env_door_locked")
        door_open_tile = self.sprites.get("env_door_open")
        spawn_tile = self.sprites.get("env_spawn_pad")
        pod_tile = self.sprites.get("env_rescue_pod")
        term_tile = self.sprites.get("env_terminal_console")

        c_start = max(0, int(state.cam_x) // TILE_SIZE - 1)
        c_end = min(MAP_COLS, (int(state.cam_x) + PLAY_VIEWPORT.width) // TILE_SIZE + 2)
        r_start = max(0, int(state.cam_y) // TILE_SIZE - 1)
        r_end = min(MAP_ROWS, (int(state.cam_y) + PLAY_VIEWPORT.height) // TILE_SIZE + 2)

        for r in range(r_start, r_end):
            wy = r * TILE_SIZE + oy
            row_data = smap.grid[r]
            for c in range(c_start, c_end):
                wx = c * TILE_SIZE + ox
                ch = row_data[c]
                if ch == "#":
                    if wall_tile is not None:
                        self.screen.blit(wall_tile, (wx, wy))
                    else:
                        pygame.draw.rect(self.screen, (32, 46, 72), (wx, wy, TILE_SIZE, TILE_SIZE))
                else:
                    if floor_tile is not None:
                        self.screen.blit(floor_tile, (wx, wy))
                    else:
                        pygame.draw.rect(self.screen, (16, 26, 44), (wx, wy, TILE_SIZE, TILE_SIZE))
                    if ch == "O" and crate_tile is not None:
                        self.screen.blit(crate_tile, (wx, wy))

        # Ten cac phong trong tram khong gian
        for rm in smap.rooms:
            sx, sy = rm["center"][0] + ox, rm["center"][1] + oy
            if PLAY_VIEWPORT.left - 120 <= sx <= PLAY_VIEWPORT.right + 120 and -40 <= sy <= HEIGHT + 40:
                self.draw_center(rm["name"], sy, rm["color"], self.tiny_bold, center_x=sx)

        # Diem xuat phat
        if spawn_tile is not None:
            self.screen.blit(spawn_tile, spawn_tile.get_rect(center=(smap.spawn[0] + ox, smap.spawn[1] + oy)))

        # Cua thuong & cua khoa an ninh
        for door in smap.doors:
            tile_img = door_locked_tile if door["locked"] else door_open_tile
            for c, r in door["tiles"]:
                if tile_img is not None:
                    self.screen.blit(tile_img, (c * TILE_SIZE + ox, r * TILE_SIZE + oy))
            dcx, dcy = smap.get_door_center(door)
            lbl = "CỬA KHÓA" if door["locked"] else "CỬA MỞ"
            self.draw_center(lbl, dcy + oy - 26, RED if door["locked"] else GREEN, self.tiny_bold, center_x=dcx + ox)

        ticks = pygame.time.get_ticks()
        pulse = int(4 * math.sin(ticks * 0.008))

        # Tram sua chua / Khoi phuc dien & lien lac
        for term in smap.terminals:
            tx, ty = term["pos"][0] + ox, term["pos"][1] + oy
            col = GREEN if term["completed"] else PURPLE
            pygame.draw.circle(self.screen, col, (tx, ty), 32 + pulse, 2)
            if term_tile is not None:
                self.screen.blit(term_tile, term_tile.get_rect(center=(tx, ty)))
            lbl = f"{term['name']} [XONG]" if term["completed"] else term["name"]
            self.draw_center(lbl, ty - 38, col, self.tiny_bold, center_x=tx)
            if not term["completed"] and term["progress_ms"] > 0:
                self.draw_bar(tx - 46, ty + 32, 92, 10, term["progress_ms"], term["duration_ms"], GOLD)

        # Vat pham nhiem vu tai toa do phong (vong sang kep noi bat de nguoi choi de tim thay)
        for wi in state.world_items:
            if wi["collected"]:
                continue
            spec = MISSION_ITEMS[wi["item_id"]]
            ix, iy = wi["rect"].centerx + ox, wi["rect"].centery + oy
            if PLAY_VIEWPORT.left - 60 <= ix <= PLAY_VIEWPORT.right + 60 and -60 <= iy <= HEIGHT + 60:
                pygame.draw.circle(self.screen, WHITE, (ix, iy), 29 + pulse // 2, 1)
                pygame.draw.circle(self.screen, spec["color"], (ix, iy), 24 + pulse // 2, 3)
                self.draw_icon(spec["icon_key"], (ix, iy), max_size=44, fallback_color=spec["color"])
                self.draw_center(spec["name"], iy - 33, spec["color"], self.tiny_bold, center_x=ix)

        # Buong giai cuu phi hanh doan
        for pod in smap.crew_pods:
            cid = pod["crew_id"]
            if cid in state.map_rescued_crew:
                continue
            spec = CREW_SPECS[cid]
            cx, cy = pod["pos"][0] + ox, pod["pos"][1] + oy
            pygame.draw.circle(self.screen, GOLD, (cx, cy), 34 + pulse, 2)
            if pod_tile is not None:
                self.screen.blit(pod_tile, pod_tile.get_rect(center=(cx, cy)))
            self.draw_icon(spec["icon_key"], (cx, cy), max_size=44, fallback_color=spec["color"])
            self.draw_center(f"GIẢI CỨU: {spec['name']}", cy - 40, GOLD, self.tiny_bold, center_x=cx)

        # 3 loai quai vat 3D Sci-Fi voi animation + nhap nhay trung dan + thanh HP
        for en in state.enemies:
            ex, ey = en["rect"].centerx + ox, en["rect"].centery + oy
            if PLAY_VIEWPORT.left - 80 <= ex <= PLAY_VIEWPORT.right + 80 and -80 <= ey <= HEIGHT + 80:
                mtype = en["type"]
                mode = "hit" if en["hit_flash_ms"] > 0 else ("attack" if en["attack_anim_ms"] > 0 else "move")
                frames = self.sprites.get_anim_frames(f"st_{mtype}_{mode}")
                if frames:
                    img = frames[int(en["anim_ms"] // 110) % len(frames)]
                    if en.get("white_flash_ms", 0) > 0:
                        f_img = img.copy()
                        f_img.fill((95, 165, 195, 0), special_flags=pygame.BLEND_RGB_ADD)
                        self.screen.blit(f_img, f_img.get_rect(center=(ex, ey)))
                    else:
                        self.screen.blit(img, img.get_rect(center=(ex, ey)))
                else:
                    self.draw_icon(f"st_{mtype}", (ex, ey), max_size=54, fallback_color=en["color"])

                bw = max(44, en["rect"].width)
                bx = ex - bw // 2
                by = ey - en["rect"].height // 2 - 14
                ratio = max(0.0, en["hp"] / max(1.0, en["max_hp"]))
                bcol = GREEN if ratio > 0.5 else (YELLOW if ratio > 0.25 else RED)
                pygame.draw.rect(self.screen, (32, 18, 32), (bx, by, bw, 6), border_radius=3)
                if ratio > 0:
                    pygame.draw.rect(self.screen, bcol, (bx, by, int(bw * ratio), 6), border_radius=3)
                pygame.draw.rect(self.screen, WHITE, (bx, by, bw, 6), 1, border_radius=3)

        # Dong doi phi hanh doan di theo ho tro
        for ally in state.allies:
            spec = CREW_SPECS[ally["crew_id"]]
            ax, ay = ally["rect"].centerx + ox, ally["rect"].centery + oy
            pygame.draw.circle(self.screen, spec["color"], (ax, ay + 14), 16, 2)
            self.draw_icon(spec["icon_key"], (ax, ay - 2), max_size=46, fallback_color=spec["color"])
            self.draw_center(spec["name"].split()[0], ay - 30, spec["color"], self.tiny_bold, center_x=ax)

        # Nhan vat chinh Alien Hunter (khong meo ty le)
        px, py = state.player.centerx + ox, state.player.centery + oy
        if state.player_invuln_ms == 0 or (ticks // 70) % 2 == 0:
            pframe = state.player_anim.get_frame() if state.player_anim is not None else self.sprites.get("alien_hunter")
            if pframe is not None:
                self.screen.blit(pframe, pframe.get_rect(center=(px, py)))
            else:
                pygame.draw.circle(self.screen, CYAN, (px, py), 18)

        # Mui ten radar phan tich cua SCIENTIST
        if "scientist" in state.rescued_crew:
            target_pt = self._get_scientist_radar_target(state)
            if target_pt is not None:
                dx = target_pt[0] - state.player.centerx
                dy = target_pt[1] - state.player.centery
                if math.hypot(dx, dy) > 60:
                    ang = math.atan2(dy, dx)
                    rx = px + int(math.cos(ang) * 42)
                    ry = py + int(math.sin(ang) * 42)
                    tip = (px + int(math.cos(ang) * 56), py + int(math.sin(ang) * 56))
                    pygame.draw.line(self.screen, CYAN, (rx, ry), tip, 3)
                    pygame.draw.circle(self.screen, GOLD, tip, 4)

        # Dan Plasma, Muzzle Flash, Tia dien & Tan bien nang luong
        state.bullet_mgr.draw(self.screen, state, self.sprites, cam_eff_x, cam_eff_y)
        state.effects.draw(self.screen, self.sprites, cam_eff_x, cam_eff_y)
        for p in state.particles:
            pygame.draw.rect(self.screen, p["color"], (int(p["x"] + ox), int(p["y"] + oy), p["size"], p["size"]))
        for ft in state.floating_texts:
            self.draw_center(ft["text"], int(ft["y"] + oy), ft["color"], self.small_bold, center_x=int(ft["x"] + ox))

        self.screen.set_clip(prev_clip)

    @staticmethod
    def _get_scientist_radar_target(state):
        smap = state.station_map
        if smap is None:
            return None
        for wi in state.world_items:
            if not wi["collected"]:
                return wi["rect"].center
        for term in smap.terminals:
            if not term["completed"]:
                return term["pos"]
        for pod in smap.crew_pods:
            if pod["crew_id"] not in state.map_rescued_crew:
                return pod["pos"]
        if state.enemies:
            return state.enemies[0]["rect"].center
        return None

    # ====================================================================
    # 2. SIDEBAR BEN TRAI: MINIMAP THOI GIAN THUC + CHU THICH + MEDIAPIPE
    # ====================================================================
    def _draw_minimap(self, state, rect):
        smap = state.station_map
        if smap is None:
            return
        pygame.draw.rect(self.screen, (7, 11, 22), rect, border_radius=8)
        pygame.draw.rect(self.screen, CYAN, rect, 2, border_radius=8)

        pad = 6
        inner_w = rect.width - pad * 2
        inner_h = rect.height - pad * 2
        sx = inner_w / float(MAP_COLS)
        sy = inner_h / float(MAP_ROWS)
        ox, oy = rect.x + pad, rect.y + pad

        # Toan bo bo cuc ban do thuc te (san, tuong, vat can)
        for r in range(MAP_ROWS):
            for c in range(MAP_COLS):
                ch = smap.grid[r][c]
                if ch != "#":
                    col = (28, 58, 92) if ch == "." else (76, 98, 126)
                    pygame.draw.rect(
                        self.screen,
                        col,
                        (ox + int(c * sx), oy + int(r * sy), max(2, int(math.ceil(sx))), max(2, int(math.ceil(sy)))),
                    )

        # Cua khoa (do + gach cheo X) va cua da mo (xanh la sang) bang ky hieu khac nhau
        for door in smap.doors:
            for c, r in door["tiles"]:
                dx = ox + int(c * sx)
                dy = oy + int(r * sy)
                dw = max(4, int(math.ceil(sx)))
                dh = max(4, int(math.ceil(sy)))
                if door["locked"]:
                    pygame.draw.rect(self.screen, RED, (dx, dy, dw, dh))
                    pygame.draw.line(self.screen, WHITE, (dx, dy), (dx + dw, dy + dh), 1)
                    pygame.draw.line(self.screen, WHITE, (dx + dw, dy), (dx, dy + dh), 1)
                else:
                    pygame.draw.rect(self.screen, GREEN, (dx, dy, dw, dh), 2)

        # Tram sua chua
        for term in smap.terminals:
            tx = ox + int((term["pos"][0] / float(WORLD_W)) * inner_w)
            ty = oy + int((term["pos"][1] / float(WORLD_H)) * inner_h)
            pygame.draw.rect(self.screen, GREEN if term["completed"] else PURPLE, (tx - 4, ty - 4, 8, 8))

        # Vi tri vat pham (hinh thoi sang)
        for wi in state.world_items:
            if not wi["collected"]:
                mx = ox + int((wi["rect"].centerx / float(WORLD_W)) * inner_w)
                my = oy + int((wi["rect"].centery / float(WORLD_H)) * inner_h)
                col = MISSION_ITEMS[wi["item_id"]]["color"]
                pygame.draw.polygon(self.screen, col, [(mx, my - 4), (mx + 4, my), (mx, my + 4), (mx - 4, my)])

        # Vi tri phi hanh doan can giai cuu (vong vang ruc)
        for pod in smap.crew_pods:
            if pod["crew_id"] not in state.map_rescued_crew:
                px = ox + int((pod["pos"][0] / float(WORLD_W)) * inner_w)
                py = oy + int((pod["pos"][1] / float(WORLD_H)) * inner_h)
                pygame.draw.circle(self.screen, GOLD, (px, py), 5)
                pygame.draw.circle(self.screen, WHITE, (px, py), 2)

        # Vi tri quai vat (cham do)
        for en in state.enemies:
            ex = ox + int((en["rect"].centerx / float(WORLD_W)) * inner_w)
            ey = oy + int((en["rect"].centery / float(WORLD_H)) * inner_h)
            pygame.draw.circle(self.screen, RED, (ex, ey), 3)

        # Vi tri nguoi choi thoi gian thuc (vong cyan + loi trang)
        ppx = ox + int((state.player.centerx / float(WORLD_W)) * inner_w)
        ppy = oy + int((state.player.centery / float(WORLD_H)) * inner_h)
        pygame.draw.circle(self.screen, CYAN, (ppx, ppy), 6, 2)
        pygame.draw.circle(self.screen, WHITE, (ppx, ppy), 3)

    def _draw_left_sidebar(self, state, mp):
        pygame.draw.rect(self.screen, METAL_DARK, LEFT_PANEL_RECT)
        pygame.draw.line(self.screen, CYAN, (LEFT_PANEL_RECT.right - 1, 0), (LEFT_PANEL_RECT.right - 1, HEIGHT), 2)

        smap = state.station_map
        self.draw_text("BẢN ĐỒ TRẠM (MINIMAP)", 14, 12, CYAN, self.small_bold)
        self.draw_text_fit(f"{smap.code}: {smap.name}", 14, 32, 248, BLUE, self.tiny_bold)

        # Minimap lon ro net (ty le dung 32x22)
        mm_rect = pygame.Rect(14, 54, 248, 174)
        self._draw_minimap(state, mm_rect)

        # Chu thich ky hieu Minimap
        ly = 238
        self.draw_text("CHÚ THÍCH BẢN ĐỒ:", 14, ly, CYAN, self.tiny_bold)
        ly += 20
        legend = [
            ("Người chơi", WHITE, "player"),
            ("Quái vật", RED, "dot"),
            ("Vật phẩm", CYAN, "diamond"),
            ("Phi hành đoàn", GOLD, "crew"),
            ("Cửa khóa [X]", RED, "door_lock"),
            ("Cửa đã mở", GREEN, "door_open"),
        ]
        for idx, (lbl, col, shape) in enumerate(legend):
            lx = 16 + (idx % 2) * 126
            ry = ly + (idx // 2) * 22
            if shape == "player":
                pygame.draw.circle(self.screen, CYAN, (lx + 6, ry + 7), 5, 2)
                pygame.draw.circle(self.screen, WHITE, (lx + 6, ry + 7), 2)
            elif shape == "dot":
                pygame.draw.circle(self.screen, col, (lx + 6, ry + 7), 4)
            elif shape == "diamond":
                pygame.draw.polygon(self.screen, col, [(lx + 6, ry + 2), (lx + 11, ry + 7), (lx + 6, ry + 12), (lx + 1, ry + 7)])
            elif shape == "crew":
                pygame.draw.circle(self.screen, GOLD, (lx + 6, ry + 7), 5)
            elif shape == "door_lock":
                pygame.draw.rect(self.screen, RED, (lx + 1, ry + 2, 10, 10))
                pygame.draw.line(self.screen, WHITE, (lx + 1, ry + 2), (lx + 11, ry + 12), 1)
            else:
                pygame.draw.rect(self.screen, GREEN, (lx + 1, ry + 2, 10, 10), 2)
            self.draw_text(lbl, lx + 18, ry, WHITE, self.tiny_font)

        # Khung trang thai dieu khien MediaPipe 2 tay
        ctrl_box = pygame.Rect(14, 336, 248, 298)
        pygame.draw.rect(self.screen, PANEL, ctrl_box, border_radius=10)
        pygame.draw.rect(self.screen, BLUE, ctrl_box, 1, border_radius=10)
        cy = ctrl_box.y + 10
        self.draw_text("ĐIỀU KHIỂN MEDIAPIPE", ctrl_box.x + 10, cy, CYAN, self.small_bold)
        cy += 24
        self.draw_text("TAY TRÁI:", ctrl_box.x + 10, cy, BLUE, self.tiny_bold)
        cy += 16
        self.draw_text_fit(state.left_hand_status, ctrl_box.x + 12, cy, 224, CYAN, self.tiny_bold)
        cy += 22
        self.draw_text("TAY PHẢI:", ctrl_box.x + 10, cy, BLUE, self.tiny_bold)
        cy += 16
        r_col = GREEN if state.auto_attack_firing else MUTED
        self.draw_text_fit(state.right_hand_status, ctrl_box.x + 12, cy, 224, r_col, self.tiny_bold)
        cy += 24
        pygame.draw.line(self.screen, (36, 62, 100), (ctrl_box.x + 10, cy), (ctrl_box.right - 10, cy), 1)
        cy += 10

        guide_lines = [
            ("• Trái 1 ngón:", "Di chuyển 8 hướng", CYAN),
            ("• Trái 5 ngón:", "Nhặt vật phẩm gần", GOLD),
            ("• Phải 5 ngón:", "Bắn súng Plasma", GREEN),
            ("• Phải <5 ngón:", "Ngừng bắn ngay", ORANGE),
            ("• Phím E / F:", "Mở cửa / Giải cứu", WHITE),
            ("• WASD / SPC:", "Dự phòng bàn phím", MUTED),
            ("• Phím V / P:", "Đổi góc cam / Dừng", MUTED),
        ]
        for k_lbl, v_lbl, col in guide_lines:
            self.draw_text(k_lbl, ctrl_box.x + 10, cy, col, self.tiny_bold)
            self.draw_text_fit(v_lbl, ctrl_box.x + 116, cy, 124, WHITE if col != MUTED else MUTED, self.tiny_font)
            cy += 22

        # Nut mo Scanner AI & dung Medkit
        scan_lbl = "SCANNER AI [O]: BẬT" if state.scanner_open else "MỞ SCANNER AI [O]"
        self.draw_button(HUD_SCANNER_BUTTON, scan_lbl, hovered=HUD_SCANNER_BUTTON.collidepoint(mp), accent=PURPLE)
        mk_cnt = state.inventory.get("medical_kit", 0)
        self.draw_button(
            HUD_MEDKIT_BUTTON,
            f"DÙNG MEDKIT ({mk_cnt}) [M]",
            active=mk_cnt > 0 and state.player_hp < state.player_max_hp,
            hovered=HUD_MEDKIT_BUTTON.collidepoint(mp),
            accent=GREEN,
        )

    # ====================================================================
    # 3. SIDEBAR BEN PHAI: NHIEM VU + TIEN DO + KHO 7 VAT PHAM + 4 PHI HANH DOAN
    # ====================================================================
    def _draw_right_sidebar(self, state):
        pygame.draw.rect(self.screen, METAL_DARK, RIGHT_PANEL_RECT)
        pygame.draw.line(self.screen, CYAN, (RIGHT_PANEL_RECT.left, 0), (RIGHT_PANEL_RECT.left, HEIGHT), 2)

        rx = RIGHT_PANEL_RECT.x + 12
        max_w = RIGHT_PANEL_RECT.width - 24
        smap = state.station_map
        rows, progress_ratio = state.get_mission_checklist()
        pct = int(round(progress_ratio * 100))

        self.draw_text("BẢNG NHIỆM VỤ", rx, 12, CYAN, self.small_bold)
        self.draw_text_fit(smap.vn_name, rx, 32, max_w, BLUE, self.tiny_bold)

        # Tien do hoan thanh man
        self.draw_text(f"TIẾN ĐỘ HOÀN THÀNH: {pct}%", rx, 56, GOLD if pct >= 100 else WHITE, self.tiny_bold)
        self.draw_bar(rx, 74, max_w, 14, pct, 100, GREEN if pct >= 100 else CYAN)

        # Danh sach nhiem vu (quai, vat pham, sua chua, giai cuu)
        y = 100
        box_m = pygame.Rect(rx, y, max_w, 150)
        pygame.draw.rect(self.screen, PANEL, box_m, border_radius=8)
        pygame.draw.rect(self.screen, BLUE, box_m, 1, border_radius=8)
        my = box_m.y + 8
        for r in rows:
            mark = "[OK]" if r["done"] else "[  ]"
            col = GREEN if r["done"] else WHITE
            self.draw_text_fit(f"{mark} {r['label']} ({r['cur']}/{r['req']})", box_m.x + 8, my, max_w - 16, col, self.tiny_bold if r["done"] else self.tiny_font)
            my += 21

        # Kho 7 vat pham nhiem vu
        y = box_m.bottom + 14
        self.draw_text("KHO VẬT PHẨM (7 LOẠI)", rx, y, CYAN, self.tiny_bold)
        y += 18
        box_i = pygame.Rect(rx, y, max_w, 198)
        pygame.draw.rect(self.screen, PANEL, box_i, border_radius=8)
        pygame.draw.rect(self.screen, PURPLE, box_i, 1, border_radius=8)
        iy = box_i.y + 8
        for item_id in MISSION_ITEM_ORDER:
            spec = MISSION_ITEMS[item_id]
            qty = state.inventory.get(item_id, 0)
            req = smap.objectives.get("items", {}).get(item_id, 0)
            self.draw_icon(spec["icon_key"], (box_i.x + 18, iy + 11), max_size=22, fallback_color=spec["color"])
            self.draw_text_fit(spec["name"], box_i.x + 34, iy + 4, 152, spec["color"] if qty > 0 else MUTED, self.tiny_bold)
            q_txt = f"{qty}/{req}" if req > 0 else f"x{qty}"
            q_col = GREEN if (req > 0 and qty >= req) else (WHITE if qty > 0 else MUTED)
            self.draw_text(q_txt, box_i.right - 36, iy + 4, q_col, self.tiny_bold)
            iy += 26

        # Danh sach 4 phi hanh doan & trang thai giai cuu
        y = box_i.bottom + 14
        self.draw_text(f"PHI HÀNH ĐOÀN ({len(state.rescued_crew)}/4)", rx, y, GOLD, self.tiny_bold)
        y += 18
        box_c = pygame.Rect(rx, y, max_w, HEIGHT - y - 14)
        pygame.draw.rect(self.screen, PANEL, box_c, border_radius=8)
        pygame.draw.rect(self.screen, GOLD, box_c, 1, border_radius=8)

        cy = box_c.y + 10
        row_h = max(44, (box_c.height - 16) // 4)
        for cid in CREW_ORDER:
            spec = CREW_SPECS[cid]
            has = cid in state.rescued_crew
            self.draw_icon(spec["icon_key"], (box_c.x + 24, cy + 18), max_size=34, fallback_color=spec["color"])
            self.draw_text_fit(spec["name"], box_c.x + 48, cy + 2, max_w - 56, spec["color"] if has else MUTED, self.tiny_bold)
            if has:
                if cid == "security_officer":
                    st_t = "ĐÃ CỨU • Bắn hỗ trợ"
                elif cid == "medical_officer":
                    max_h = EASY_MODE_CONFIG["medic_ally_max_heals"]
                    st_t = f"ĐÃ CỨU • Hồi HP ({state.medic_heals_left}/{max_h})"
                elif cid == "engineer":
                    st_t = "ĐÃ CỨU • Sửa nhanh 2x"
                else:
                    st_t = "ĐÃ CỨU • Radar phân tích"
                st_c = GREEN
            else:
                st_t = f"CHƯA CỨU • Map {spec['home_map']}"
                st_c = ORANGE
            self.draw_text_fit(st_t, box_c.x + 48, cy + 20, max_w - 56, st_c, self.tiny_font)
            cy += row_h

    def _draw_webcam_preview(self, rect, hand_ctrl):
        if rect is None:
            return
        header = pygame.Rect(rect.x, rect.y - 18, rect.width, 18)
        pygame.draw.rect(self.screen, (10, 18, 36), header, border_top_left_radius=6, border_top_right_radius=6)
        bcol = CYAN if hand_ctrl.camera_ok else ORANGE
        pygame.draw.rect(self.screen, bcol, header, 1, border_top_left_radius=6, border_top_right_radius=6)
        self.draw_center("WEBCAM • MEDIAPIPE [V]", header.centery, bcol, self.tiny_bold, center_x=header.centerx)

        surf = getattr(hand_ctrl, "webcam_surface", None)
        if hand_ctrl.camera_ok and surf is not None:
            self.screen.blit(surf, rect.topleft)
        else:
            pygame.draw.rect(self.screen, (12, 18, 34), rect)
            self.draw_center("Không tìm thấy webcam", rect.centery, ORANGE, self.tiny_bold, center_x=rect.centerx)
        pygame.draw.rect(self.screen, bcol, rect, 2)

    def draw_playing(self, state, hand_ctrl, mouse_pos=None):
        mp = mouse_pos or (-1, -1)

        # 1. Khu vuc giua: Gameplay ban do thuc te (khong bi bang che)
        self._draw_world_in_viewport(state)

        # 2. Thanh chien dau gon tren mep tren khu vuc gameplay (HP + Quai + Ten khu vuc)
        bar_x = PLAY_VIEWPORT.x + 10
        bar_y = 8
        self.screen.blit(self._top_combat_bar, (bar_x, bar_y))
        self.draw_icon("hud_hp", (bar_x + 20, bar_y + 21), max_size=18, fallback_color=RED)
        self.draw_text("HP", bar_x + 34, bar_y + 13, WHITE, self.small_bold)
        hp_col = GREEN if state.player_hp > 35 else RED
        self.draw_bar(bar_x + 58, bar_y + 13, 146, 16, state.player_hp, state.player_max_hp, hp_col)
        self.draw_text(f"{int(state.player_hp)}/{int(state.player_max_hp)}", bar_x + 210, bar_y + 13, WHITE, self.small_bold)

        smap = state.station_map
        self.draw_center(f"{smap.code} – {smap.name} [EASY]", bar_y + 21, CYAN, self.tiny_bold, center_x=PLAY_VIEWPORT.centerx + 46)
        kills_now = sum(state.map_kills_by_type.values())
        rem_total = len(state.enemies) + len(state.pending_monster_spawns)
        self.draw_text(
            f"QUÁI DIỆT: {kills_now} | CÒN: {rem_total}",
            PLAY_VIEWPORT.right - 188,
            bar_y + 14,
            ORANGE,
            self.tiny_bold,
        )

        # 3. Hai sidebar Ben Trai (Minimap) & Ben Phai (Nhiem vu)
        self._draw_left_sidebar(state, mp)
        self._draw_right_sidebar(state)

        # 4. Webcam gon o goc duoi ben phai KHU VUC GAMEPLAY
        if not state.scanner_open:
            cam_rect = state.get_webcam_rect()
            if cam_rect is not None:
                self._draw_webcam_preview(cam_rect, hand_ctrl)

        # 5. Banner thong bao & Goi y tuong tac (nam gon trong khu vuc gameplay)
        if state.banner_timer > 0 and state.banner_text:
            max_bw = PLAY_VIEWPORT.width - 40
            btxt = state.banner_text
            if self.small_bold.size(btxt)[0] > max_bw - 24:
                while len(btxt) > 12 and self.small_bold.size(btxt + "...")[0] > max_bw - 24:
                    btxt = btxt[:-1]
                btxt += "..."
            bw = min(max_bw, max(280, self.small_bold.size(btxt)[0] + 28))
            bx = PLAY_VIEWPORT.centerx - bw // 2
            box = pygame.Rect(bx, 58, bw, 32)
            bg = pygame.Surface(box.size, pygame.SRCALPHA)
            bg.fill((10, 18, 36, 228))
            self.screen.blit(bg, box.topleft)
            pygame.draw.rect(self.screen, state.banner_color, box, 2, border_radius=8)
            self.draw_center(btxt, box.centery, state.banner_color, self.small_bold, center_x=box.centerx)

        if state.nearby_prompt and not state.scanner_open:
            max_pw = PLAY_VIEWPORT.width - 210
            pw = min(max_pw, max(280, self.tiny_bold.size(state.nearby_prompt)[0] + 28))
            pbox = pygame.Rect(PLAY_VIEWPORT.x + 14, PLAY_VIEWPORT.bottom - 52, pw, 30)
            bg = pygame.Surface(pbox.size, pygame.SRCALPHA)
            bg.fill((12, 24, 48, 232))
            self.screen.blit(bg, pbox.topleft)
            pygame.draw.rect(self.screen, GOLD, pbox, 2, border_radius=8)
            self.draw_text_fit(state.nearby_prompt, pbox.x + 12, pbox.y + 7, pbox.width - 24, GOLD, self.tiny_bold)

        # 6. Modal AI Scanner khi mo
        if state.scanner_open:
            self._draw_scanner_overlay(state, hand_ctrl, mp)

    def _draw_scanner_overlay(self, state, hand_ctrl, mp):
        dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        dim.fill((6, 10, 22, 210))
        self.screen.blit(dim, (0, 0))

        modal = pygame.Rect(WIDTH // 2 - 470, 82, 940, 560)
        pygame.draw.rect(self.screen, (12, 20, 40), modal, border_radius=16)
        pygame.draw.rect(self.screen, CYAN, modal, 3, border_radius=16)

        self.draw_center("CHẾ ĐỘ AI SCANNER — NHẬN DIỆN VẬT PHẨM NHIỆM VỤ", modal.y + 30, CYAN, self.font)
        self.draw_center(
            "Đưa đồ vật thật vào trước camera -> Kiểm tra kết quả AI -> Nhấn XÁC NHẬN THU THẬP [ENTER]",
            modal.y + 58,
            MUTED,
            self.tiny_font,
        )

        cam_box = pygame.Rect(modal.x + 32, modal.y + 88, 360, 270)
        surf = getattr(hand_ctrl, "webcam_large_surface", None)
        if hand_ctrl.camera_ok and surf is not None:
            self.screen.blit(surf, cam_box.topleft)
        else:
            pygame.draw.rect(self.screen, (16, 22, 38), cam_box)
            self.draw_center("KHÔNG KẾT NỐI ĐƯỢC CAMERA!", cam_box.centery - 12, RED, self.small_bold, center_x=cam_box.centerx)
            self.draw_center("Không tự cấp vật phẩm khi không có camera.", cam_box.centery + 14, ORANGE, self.tiny_font, center_x=cam_box.centerx)
        pygame.draw.rect(self.screen, PURPLE, cam_box, 2)

        info_box = pygame.Rect(cam_box.right + 24, cam_box.y, modal.right - cam_box.right - 56, 270)
        pygame.draw.rect(self.screen, (16, 26, 50), info_box, border_radius=12)
        pygame.draw.rect(self.screen, BLUE, info_box, 2, border_radius=12)

        summary = state.scanner_summary or {}
        ready = bool(summary.get("ready", False))
        cand = summary.get("candidate_item")
        cd_ms = int(summary.get("candidate_cooldown_ms", 0))

        self.draw_text("KẾT QUẢ NHẬN DIỆN AI (EfficientDet-Lite0):", info_box.x + 14, info_box.y + 12, CYAN, self.tiny_bold)
        if not ready:
            self.draw_text("LỖI: Chưa nạp được mô hình AI!", info_box.x + 14, info_box.y + 44, RED, self.small_bold)
            self.draw_text_fit(summary.get("error_reason", ""), info_box.x + 14, info_box.y + 72, info_box.width - 28, ORANGE, self.tiny_font)
        elif cand is not None and cand.get("mission_item"):
            spec = MISSION_ITEMS[cand["mission_item"]]
            self.draw_icon(spec["icon_key"], (info_box.x + 56, info_box.y + 92), max_size=70, fallback_color=spec["color"])
            self.draw_text(spec["name"], info_box.x + 106, info_box.y + 52, spec["color"], self.font)
            self.draw_text(spec["vn_name"], info_box.x + 106, info_box.y + 78, WHITE, self.small_bold)
            self.draw_text(f"Lớp AI: {cand['label']}  |  Độ tin cậy: {int(cand['score'] * 100)}%", info_box.x + 106, info_box.y + 102, GREEN, self.tiny_bold)
            self.draw_text_fit(f"Công dụng: {spec['usage']}", info_box.x + 14, info_box.y + 148, info_box.width - 28, CYAN, self.tiny_font)
            cur_qty = state.inventory.get(cand["mission_item"], 0)
            self.draw_text(f"Số lượng trong kho hiện tại: {cur_qty}", info_box.x + 14, info_box.y + 170, GOLD, self.tiny_bold)
            if cd_ms > 0:
                sec = max(1, (cd_ms + 999) // 1000)
                self.draw_text(f"Đang chờ chống cộng lặp: {sec}s", info_box.x + 14, info_box.y + 196, ORANGE, self.tiny_bold)
            else:
                self.draw_text("HỢP LỆ! Nhấn XÁC NHẬN THU THẬP [ENTER] để cộng vào kho.", info_box.x + 14, info_box.y + 196, GREEN, self.tiny_bold)
        else:
            self.draw_text("CHƯA NHẬN DIỆN ĐƯỢC VẬT PHẨM HỢP LỆ", info_box.x + 14, info_box.y + 56, ORANGE, self.small_bold)
            self.draw_text_fit(summary.get("status_text", "Đưa vật thể vào khung hình camera..."), info_box.x + 14, info_box.y + 88, info_box.width - 28, WHITE, self.tiny_font)
            self.draw_text("Hệ thống chỉ chấp nhận các lớp COCO được hỗ trợ", info_box.x + 14, info_box.y + 118, MUTED, self.tiny_font)
            self.draw_text(
                f"với độ tin cậy >= {int(EASY_MODE_CONFIG['scanner_score_threshold'] * 100)}% — Nhấn THỬ QUÉT LẠI [R] để thử lại.",
                info_box.x + 14,
                info_box.y + 138,
                CYAN,
                self.tiny_font,
            )

        if state.scanner_feedback_timer > 0 and state.scanner_feedback:
            self.draw_text_fit(state.scanner_feedback, info_box.x + 14, info_box.bottom - 30, info_box.width - 28, state.scanner_feedback_color, self.tiny_bold)

        hint_y = cam_box.bottom + 18
        self.draw_text("GỢI Ý ĐỒ VẬT THẬT CHO CÁC VẬT PHẨM NHIỆM VỤ (COCO):", modal.x + 32, hint_y, GOLD, self.tiny_bold)
        hy = hint_y + 22
        req_items = list(state.station_map.objectives.get("items", {}).keys()) + ["medical_kit"]
        seen = []
        for k in req_items:
            if k not in seen:
                seen.append(k)
        for item_id in seen[:4]:
            spec = MISSION_ITEMS[item_id]
            cur = state.get_item_progress_count(item_id)
            req = state.station_map.objectives.get("items", {}).get(item_id, 0)
            req_s = f" ({cur}/{req})" if req > 0 else f" (Kho: {cur})"
            self.draw_text_fit(f"• {spec['name']}{req_s}: {spec['scan_hint']}", modal.x + 36, hy, 560, WHITE, self.tiny_font)
            hy += 20

        can_confirm = bool(ready and cand is not None and cand.get("mission_item") and cd_ms == 0)
        self.draw_button(SCANNER_CONFIRM_BUTTON, "XÁC NHẬN THU THẬP [ENTER]", active=can_confirm, hovered=SCANNER_CONFIRM_BUTTON.collidepoint(mp), accent=GREEN)
        self.draw_button(SCANNER_RETRY_BUTTON, "THỬ QUÉT LẠI [R]", hovered=SCANNER_RETRY_BUTTON.collidepoint(mp), accent=CYAN)
        self.draw_button(SCANNER_CLOSE_BUTTON, "ĐÓNG [ESC]", hovered=SCANNER_CLOSE_BUTTON.collidepoint(mp), accent=ORANGE)

    # ====================================================================
    # 4. CAC MAN HINH CHINH (HOME, MAP SELECT, CREW, MISSION COMPLETED, VICTORY, GAME OVER)
    # ====================================================================
    def draw_home(self, state, mouse_pos=None):
        mp = mouse_pos or (-1, -1)
        if state.audio is not None:
            m_txt = "ÂM: TẮT" if state.audio.muted else f"ÂM: {int(round(state.audio.volume * 100))}%"
            self.draw_button(AUDIO_MUTE_BUTTON, m_txt, hovered=AUDIO_MUTE_BUTTON.collidepoint(mp))
            self.draw_button(AUDIO_VOL_DOWN_BUTTON, "-", hovered=AUDIO_VOL_DOWN_BUTTON.collidepoint(mp))
            self.draw_button(AUDIO_VOL_UP_BUTTON, "+", hovered=AUDIO_VOL_UP_BUTTON.collidepoint(mp))
        self.draw_button(LOW_FX_BUTTON, "GIẢM HIỆU ỨNG [F9]: BẬT" if state.low_fx_mode else "GIẢM HIỆU ỨNG [F9]: TẮT", hovered=LOW_FX_BUTTON.collidepoint(mp), accent=PURPLE)

        self.draw_center("ALIEN HUNTER", 92, CYAN, self.title_font)
        self.draw_center("ABANDONED SPACE STATION • NĂM 2158 • EASY MODE", 142, GREEN, self.font)
        self.draw_center(
            "Tay Trái 1 Ngón Trỏ: Di Chuyển • Tay Trái 5 Ngón: Nhặt Vật Phẩm • Tay Phải 5 Ngón: Bắn Plasma",
            174,
            WHITE,
            self.small_bold,
        )

        self.draw_icon("st_alien_grunt", (WIDTH // 2 - 250, 256), max_size=96)
        self.draw_icon("alien_hunter", (WIDTH // 2 - 90, 252), max_size=108)
        self.draw_icon("crew_security_officer", (WIDTH // 2 + 90, 254), max_size=102)
        self.draw_icon("st_alien_tank", (WIDTH // 2 + 250, 252), max_size=110)

        self.draw_button(HOME_PLAY_BUTTON, f"TIẾP TỤC NHIỆM VỤ (MAP {min(state.unlocked_map, state.selected_map)})", hovered=HOME_PLAY_BUTTON.collidepoint(mp), accent=CYAN)
        self.draw_button(HOME_STAGE_BUTTON, "CHỌN BẢN ĐỒ TRẠM (3 MAP)", hovered=HOME_STAGE_BUTTON.collidepoint(mp), accent=BLUE)
        self.draw_button(HOME_CREW_BUTTON, f"PHI HÀNH ĐOÀN & KHO ĐỒ ({len(state.rescued_crew)}/4)", hovered=HOME_CREW_BUTTON.collidepoint(mp), accent=GOLD)
        self.draw_button(HOME_INTRO_BUTTON, "HƯỚNG DẪN & HỒ SƠ AI SCANNER", hovered=HOME_INTRO_BUTTON.collidepoint(mp), accent=PURPLE)
        self.draw_button(HOME_EXIT_BUTTON, "THOÁT GAME", hovered=HOME_EXIT_BUTTON.collidepoint(mp), accent=RED)

        self.draw_text(f"BẢN ĐỒ MỞ KHÓA: {state.unlocked_map}/3", 24, 18, CYAN, self.small_bold)
        self.draw_text(f"PHI HÀNH ĐOÀN ĐÃ CỨU: {len(state.rescued_crew)}/4", 24, 42, GOLD, self.small_bold)
        self.draw_text(f"QUÁI ĐÃ DIỆT: {state.total_kills}  |  AI QUÉT: {state.total_scanned_items}", 24, 66, WHITE, self.tiny_font)
        self.draw_text("ENTER: Bắt đầu | F11: Toàn màn hình | F9: Giảm hiệu ứng | ESC: Thoát", 24, HEIGHT - 28, MUTED, self.tiny_font)

    def draw_map_select(self, state, mouse_pos=None):
        mp = mouse_pos or (-1, -1)
        self.draw_center("CHỌN KHU VỰC TRẠM KHÔNG GIAN (3 BẢN ĐỒ RIÊNG BIỆT)", 92, CYAN, self.big_font)
        self.draw_center("Hoàn thành đủ nhiệm vụ mỗi khu vực để mở khóa khu vực kế tiếp!", 142, MUTED, self.small_font)

        icons = {1: "st_alien_grunt", 2: "st_alien_runner", 3: "st_alien_tank"}
        for mid in (1, 2, 3):
            rect = MAP_BUTTONS[mid]
            meta = MAP_META[mid]
            unlocked = mid <= state.unlocked_map
            completed = mid in state.completed_maps
            hov = rect.collidepoint(mp) and unlocked

            fill = (24, 42, 78) if hov else ((14, 24, 46) if unlocked else (14, 16, 28))
            border = YELLOW if hov else (GREEN if completed else (meta["accent"] if unlocked else (58, 66, 92)))
            pygame.draw.rect(self.screen, fill, rect, border_radius=14)
            pygame.draw.rect(self.screen, border, rect, 3 if unlocked else 2, border_radius=14)

            self.draw_center(f"MAP {mid}", rect.y + 30, WHITE if unlocked else MUTED, self.font, center_x=rect.centerx)
            self.draw_center(meta["name"], rect.y + 62, meta["accent"] if unlocked else MUTED, self.small_bold, center_x=rect.centerx)
            self.draw_center(meta["vn_name"], rect.y + 84, WHITE if unlocked else MUTED, self.tiny_font, center_x=rect.centerx)

            self.draw_icon(icons[mid], (rect.centerx, rect.y + 162), max_size=98, fallback_color=meta["accent"])

            parts = meta["summary"].split(" • ")
            py = rect.y + 234
            for pt in parts[:4]:
                self.draw_center(pt, py, CYAN if unlocked else MUTED, self.tiny_font, center_x=rect.centerx)
                py += 19

            st_txt = "[ĐÃ HOÀN THÀNH] CHƠI LẠI" if completed else ("SẴN SÀNG TRIỂN KHAI" if unlocked else f"KHÓA (HOÀN THÀNH MAP {mid - 1})")
            st_col = GREEN if completed else (GOLD if unlocked else RED)
            self.draw_center(st_txt, rect.bottom - 30, st_col, self.small_bold, center_x=rect.centerx)

        self.draw_button(BACK_BUTTON, "QUAY LẠI", hovered=BACK_BUTTON.collidepoint(mp))
        if state.banner_timer > 0 and state.banner_text:
            self.draw_center(state.banner_text, HEIGHT - 54, state.banner_color, self.small_bold)

    def draw_crew_status(self, state, mouse_pos=None):
        mp = mouse_pos or (-1, -1)
        self.draw_center("PHI HÀNH ĐOÀN & KHO VẬT PHẨM NHIỆM VỤ", 64, CYAN, self.big_font)

        self.draw_text("ĐỘI PHI HÀNH ĐOÀN HỖ TRỢ (LƯU QUA CÁC MÀN):", 74, 114, GOLD, self.small_bold)
        cw = 292
        for i, cid in enumerate(CREW_ORDER):
            spec = CREW_SPECS[cid]
            rescued = cid in state.rescued_crew
            card = pygame.Rect(74 + i * (cw + 14), 144, cw, 224)
            pygame.draw.rect(self.screen, (14, 24, 48) if rescued else (14, 16, 30), card, border_radius=12)
            pygame.draw.rect(self.screen, GOLD if rescued else (60, 68, 92), card, 2, border_radius=12)
            self.draw_icon(spec["icon_key"], (card.centerx, card.y + 62), max_size=90, fallback_color=spec["color"])
            self.draw_center(spec["name"], card.y + 122, spec["color"] if rescued else MUTED, self.small_bold, center_x=card.centerx)
            self.draw_center(spec["role"], card.y + 144, WHITE if rescued else MUTED, self.tiny_font, center_x=card.centerx)
            st = "ĐÃ GIẢI CỨU" if rescued else f"Mắc kẹt: Map {spec['home_map']}"
            self.draw_center(st, card.y + 168, GREEN if rescued else ORANGE, self.tiny_bold, center_x=card.centerx)
            self.draw_text_fit(spec["ability_desc"], card.x + 12, card.y + 194, card.width - 24, MUTED, self.tiny_font)

        self.draw_text("KHO ĐỒ 7 VẬT PHẨM NHIỆM VỤ:", 74, 396, PURPLE, self.small_bold)
        iw = 166
        for i, item_id in enumerate(MISSION_ITEM_ORDER):
            spec = MISSION_ITEMS[item_id]
            qty = state.inventory.get(item_id, 0)
            card = pygame.Rect(74 + i * (iw + 8), 426, iw, 182)
            pygame.draw.rect(self.screen, (14, 22, 44), card, border_radius=10)
            pygame.draw.rect(self.screen, spec["color"] if qty > 0 else (56, 66, 88), card, 2, border_radius=10)
            self.draw_icon(spec["icon_key"], (card.centerx, card.y + 52), max_size=62, fallback_color=spec["color"])
            self.draw_center(spec["name"].split()[0], card.y + 98, spec["color"], self.tiny_bold, center_x=card.centerx)
            self.draw_center(f"Số lượng: {qty}", card.y + 122, WHITE if qty > 0 else MUTED, self.small_bold, center_x=card.centerx)
            self.draw_center(spec["vn_name"][:18], card.y + 150, MUTED, self.tiny_font, center_x=card.centerx)

        self.draw_button(BACK_BUTTON, "QUAY LẠI", hovered=BACK_BUTTON.collidepoint(mp))

    def draw_mission_completed(self, state, mouse_pos=None):
        mp = mouse_pos or (-1, -1)
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((6, 12, 26, 224))
        self.screen.blit(overlay, (0, 0))

        panel = pygame.Rect(WIDTH // 2 - 430, 62, 860, 630)
        pygame.draw.rect(self.screen, (12, 22, 44), panel, border_radius=16)
        pygame.draw.rect(self.screen, GREEN, panel, 3, border_radius=16)

        smap = state.station_map
        self.draw_center("MISSION COMPLETED", panel.y + 44, GREEN, self.big_font)
        self.draw_center(f"{smap.code} – {smap.name} ({smap.vn_name})", panel.y + 88, CYAN, self.font)

        lx = panel.x + 38
        y = panel.y + 132
        self.draw_text("NHIỆM VỤ ĐÃ HOÀN THÀNH:", lx, y, GOLD, self.small_bold)
        y += 28
        rows, _ = state.get_mission_checklist()
        for r in rows:
            self.draw_text(f"[OK] {r['label']} ({r['cur']}/{r['req']})", lx + 8, y, GREEN, self.small_font)
            y += 26

        y += 14
        kills_total = sum(state.map_kills_by_type.values())
        self.draw_text(f"SỐ QUÁI ĐÃ TIÊU DIỆT TRONG MÀN: {kills_total}", lx, y, ORANGE, self.small_bold)
        y += 30
        self.draw_text(f"PHI HÀNH ĐOÀN ĐÃ GIẢI CỨU: {len(state.map_rescued_crew)} (Tổng đội: {len(state.rescued_crew)}/4)", lx, y, CYAN, self.small_bold)
        y += 32
        cx = lx + 36
        for cid in sorted(state.map_rescued_crew):
            spec = CREW_SPECS[cid]
            self.draw_icon(spec["icon_key"], (cx, y + 26), max_size=54, fallback_color=spec["color"])
            self.draw_center(spec["name"].split()[0], y + 64, GOLD, self.tiny_bold, center_x=cx)
            cx += 98

        rx = panel.centerx + 30
        ry = panel.y + 132
        self.draw_text("VẬT PHẨM ĐÃ THU THẬP:", rx, ry, PURPLE, self.small_bold)
        ry += 28
        shown_any = False
        for item_id in MISSION_ITEM_ORDER:
            cnt = state.map_items_collected.get(item_id, 0)
            if cnt > 0:
                shown_any = True
                spec = MISSION_ITEMS[item_id]
                self.draw_icon(spec["icon_key"], (rx + 18, ry + 12), max_size=26, fallback_color=spec["color"])
                self.draw_text(f"{spec['name']}  x{cnt}", rx + 42, ry + 4, spec["color"], self.small_bold)
                ry += 32
        if not shown_any:
            self.draw_text("Đã sử dụng vật phẩm từ kho trạm.", rx, ry, MUTED, self.small_font)

        if smap.id < 3:
            unlock_msg = f"ĐÃ MỞ KHÓA: MAP {smap.id + 1} – {MAP_META[smap.id + 1]['name']}!"
            btn_lbl = "CONTINUE [ENTER]"
        else:
            unlock_msg = "TẤT CẢ 3 KHU VỰC ĐÃ ĐƯỢC GIẢI PHÓNG!"
            btn_lbl = "CONTINUE — KẾT THÚC"
        self.draw_center(unlock_msg, panel.bottom - 110, GOLD, self.font)

        self.draw_button(MISSION_CONTINUE_BUTTON, btn_lbl, hovered=MISSION_CONTINUE_BUTTON.collidepoint(mp), accent=GREEN)
        self.draw_button(MISSION_HOME_BUTTON, "VỀ MENU", hovered=MISSION_HOME_BUTTON.collidepoint(mp), accent=CYAN)

    def draw_paused(self, state, hand_ctrl):
        self.draw_playing(state, hand_ctrl)
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 168))
        self.screen.blit(overlay, (0, 0))
        self.draw_center("TẠM DỪNG NHIỆM VỤ", HEIGHT // 2 - 42, CYAN)
        self.draw_center("Nhấn P hoặc nhấp chuột để tiếp tục khám phá trạm", HEIGHT // 2 + 12, WHITE, self.font)
        self.draw_center("Nhấn ESC để về Trang Chủ", HEIGHT // 2 + 48, MUTED, self.small_font)

    def draw_victory(self, state, mouse_pos=None):
        mp = mouse_pos or (-1, -1)
        self.draw_center("NHIỆM VỤ HOÀN THÀNH!", 152, GREEN, self.title_font)
        self.draw_center("TRẠM KHÔNG GIAN BỎ HOANG ĐÃ ĐƯỢC GIẢI CỨU", 216, CYAN, self.font)
        self.draw_center(
            f"Tổng quái tiêu diệt: {state.total_kills}  |  Phi hành đoàn giải cứu: {len(state.rescued_crew)}/4  |  AI Scanner: {state.total_scanned_items} vật phẩm",
            272,
            WHITE,
            self.small_bold,
        )
        for i, cid in enumerate(CREW_ORDER):
            self.draw_icon(CREW_SPECS[cid]["icon_key"], (WIDTH // 2 - 210 + i * 140, 404), max_size=104)
            self.draw_center(CREW_SPECS[cid]["name"], 474, GOLD, self.tiny_bold, center_x=WIDTH // 2 - 210 + i * 140)
        self.draw_button(VICTORY_HOME_BUTTON, "QUAY VỀ TRANG CHỦ", hovered=VICTORY_HOME_BUTTON.collidepoint(mp), accent=CYAN)

    def draw_game_over(self, state, mouse_pos=None):
        mp = mouse_pos or (-1, -1)
        panel = pygame.Rect(WIDTH // 2 - 340, 150, 680, 410)
        pygame.draw.rect(self.screen, (14, 18, 36), panel, border_radius=16)
        pygame.draw.rect(self.screen, RED, panel, 3, border_radius=16)

        self.draw_center("GAME OVER", 224, RED, self.title_font)
        map_lbl = f"{state.station_map.code} – {state.station_map.name}" if state.station_map is not None else f"MAP {state.selected_map}"
        self.draw_center(f"Alien Hunter đã cạn HP tại {map_lbl}!", 284, ORANGE, self.font)
        self.draw_center(
            f"Tổng quái tiêu diệt: {state.total_kills}  |  Phi hành đoàn đã giải cứu: {len(state.rescued_crew)}/4",
            332,
            WHITE,
            self.small_bold,
        )
        self.draw_center(
            "Chơi lại màn này sẽ khôi phục 150 HP và giữ nguyên các màn đã hoàn thành trước đó!",
            378,
            CYAN,
            self.small_font,
        )
        self.draw_button(GAME_OVER_RETRY_BUTTON, "RETRY [ENTER]", hovered=GAME_OVER_RETRY_BUTTON.collidepoint(mp), accent=GREEN)
        self.draw_button(GAME_OVER_MENU_BUTTON, "MAIN MENU [ESC]", hovered=GAME_OVER_MENU_BUTTON.collidepoint(mp), accent=CYAN)

    def render(self, state, hand_ctrl, mouse_pos=None):
        if state.game_state in ("playing", "paused", "mission_completed"):
            if state.game_state == "playing":
                self.draw_playing(state, hand_ctrl, mouse_pos=mouse_pos)
            elif state.game_state == "paused":
                self.draw_paused(state, hand_ctrl)
            else:
                self._draw_world_in_viewport(state)
                self._draw_left_sidebar(state, (-1, -1))
                self._draw_right_sidebar(state)
                self.draw_mission_completed(state, mouse_pos=mouse_pos)
            return

        self.draw_menu_bg(state)
        if state.game_state == "home":
            self.draw_home(state, mouse_pos)
        elif state.game_state == "map_select":
            self.draw_map_select(state, mouse_pos)
        elif state.game_state == "crew_status":
            self.draw_crew_status(state, mouse_pos)
        elif state.game_state == "story":
            draw_story(self, state, mouse_pos)
        elif state.game_state == "intro_menu":
            draw_intro_menu(self, state, mouse_pos)
        elif state.game_state == "intro_how_to_play":
            draw_how_to_play(self, state, mouse_pos)
        elif state.game_state == "intro_items":
            draw_items_info(self, state, mouse_pos)
        elif state.game_state == "intro_enemies":
            draw_enemies_and_crew_info(self, state, mouse_pos)
        elif state.game_state == "victory":
            self.draw_victory(state, mouse_pos)
        elif state.game_state == "game_over":
            self.draw_game_over(state, mouse_pos)
