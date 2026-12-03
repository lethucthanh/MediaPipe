import math
import random
import pygame

from game.config import (
    BACK_BUTTON,
    BOSS_INFO_BUTTON,
    CYAN,
    HEIGHT,
    HOME_EXIT_BUTTON,
    HOME_INTRO_BUTTON,
    HOME_PLAY_BUTTON,
    HOME_STAGE_BUTTON,
    INTRO_BACK_BUTTON,
    INTRO_BUFFS_BTN,
    INTRO_ENEMIES_BTN,
    INTRO_HOW_TO_PLAY_BTN,
    INTRO_MENU_BUTTON,
    INTRO_STORY_BTN,
    LEVEL_UP_CARD_RECTS,
    MAX_BOSS_MINIONS,
    MAX_ENEMY_BULLETS,
    ORANGE,
    PURPLE,
    RED,
    STAGE_BUTTONS,
    STAGE_TARGETS,
    STORY_CONTINUE_BUTTON,
    STORY_SKIP_BUTTON,
    VICTORY_HOME_BUTTON,
    WIDTH,
    YELLOW,
)

LEVEL_UP_KEYS = {
    pygame.K_1: 1,
    pygame.K_2: 2,
    pygame.K_3: 3,
}

STAGE_KEYS = {
    pygame.K_1: 1,
    pygame.K_2: 2,
    pygame.K_3: 3,
}


def handle_events(state, events, display):
    """Xu ly su kien ban phim, chuot, thay doi kich thuoc cua so va thoat game."""
    running = True

    for event in events:
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.VIDEORESIZE:
            display.handle_resize(event.w, event.h)

        elif event.type == pygame.MOUSEWHEEL:
            if state.game_state in (
                "intro_how_to_play",
                "intro_buffs",
                "intro_enemies",
                "intro_boss",
            ):
                state.scroll_info(-event.y * 42)

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_F11 or (
                event.key == pygame.K_RETURN and (event.mod & pygame.KMOD_ALT)
            ):
                display.toggle_fullscreen()
                continue

            if event.key in (pygame.K_EQUALS, pygame.K_KP_PLUS):
                display.resize_by_factor(1.15)
                continue

            if event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                display.resize_by_factor(0.87)
                continue

            if event.key == pygame.K_v:
                state.cycle_webcam_corner()
                continue

            if event.key == pygame.K_ESCAPE:
                if state.game_state == "story":
                    state.skip_story()
                elif state.game_state == "intro_boss":
                    state.open_info_screen("intro_enemies")
                elif state.game_state in (
                    "intro_how_to_play",
                    "intro_buffs",
                    "intro_enemies",
                ):
                    state.open_info_screen("intro_menu")
                elif state.game_state in (
                    "intro_menu",
                    "stage_select",
                    "playing",
                    "paused",
                    "level_up",
                    "game_over",
                    "stage_clear",
                    "victory",
                ):
                    state.save_now()
                    state.game_state = "home"
                else:
                    state.save_now()
                    running = False

            elif state.game_state == "story":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    state.advance_story()
                continue

            elif state.game_state in (
                "intro_how_to_play",
                "intro_buffs",
                "intro_enemies",
                "intro_boss",
            ):
                if event.key == pygame.K_DOWN:
                    state.scroll_info(48)
                elif event.key == pygame.K_UP:
                    state.scroll_info(-48)
                elif event.key == pygame.K_PAGEDOWN:
                    state.scroll_info(180)
                elif event.key == pygame.K_PAGEUP:
                    state.scroll_info(-180)
                continue

            elif event.key == pygame.K_RETURN:
                if state.game_state == "home":
                    state.begin_stage_with_story(state.selected_stage)
                elif state.game_state == "stage_select":
                    state.begin_stage_with_story(state.selected_stage)
                elif state.game_state == "stage_clear":
                    if state.selected_stage < 3:
                        state.begin_stage_with_story(state.selected_stage + 1)
                    else:
                        state.game_state = "stage_select"
                elif state.game_state in ("game_over", "victory"):
                    state.game_state = "stage_select"

            elif event.key == pygame.K_p:
                if state.game_state == "playing":
                    state.game_state = "paused"
                elif state.game_state == "paused":
                    state.last_play_tick = pygame.time.get_ticks()
                    state.game_state = "playing"

            elif state.game_state == "level_up" and event.key in LEVEL_UP_KEYS:
                state.choose_level_up_buff(LEVEL_UP_KEYS[event.key])

            elif state.game_state == "stage_select" and event.key in STAGE_KEYS:
                state.begin_stage_with_story(STAGE_KEYS[event.key])

            if event.key == pygame.K_SPACE:
                state.keyboard_shoot = True
            elif event.key == pygame.K_c:
                state.pending_keyboard_skills.append(("shield", 0))
            elif event.key == pygame.K_x:
                state.pending_keyboard_skills.append(("missile", 0))
            elif event.key == pygame.K_e:
                state.pending_keyboard_skills.append(("lightning", 0))
            elif event.key == pygame.K_q:
                state.pending_keyboard_skills.append(("space_bomb", 0))
            elif event.key in (pygame.K_f, pygame.K_LSHIFT):
                keys = pygame.key.get_pressed()
                if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                    tp_dir = -1
                elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                    tp_dir = 1
                else:
                    tp_dir = 1 if state.player.centerx < WIDTH // 2 else -1
                state.pending_keyboard_skills.append(("teleport", tp_dir))
            elif event.key == pygame.K_r:
                state.pending_keyboard_skills.append(("ultimate", 0))

        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_SPACE:
                state.keyboard_shoot = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = display.window_to_canvas(event.pos)

            if state.game_state == "home":
                if HOME_PLAY_BUTTON.collidepoint(mouse_pos):
                    state.begin_stage_with_story(state.selected_stage)
                elif HOME_STAGE_BUTTON.collidepoint(mouse_pos):
                    state.game_state = "stage_select"
                elif HOME_INTRO_BUTTON.collidepoint(mouse_pos):
                    state.open_info_screen("intro_menu")
                elif HOME_EXIT_BUTTON.collidepoint(mouse_pos):
                    state.save_now()
                    running = False

            elif state.game_state == "story":
                if STORY_CONTINUE_BUTTON.collidepoint(mouse_pos):
                    state.advance_story()
                elif STORY_SKIP_BUTTON.collidepoint(mouse_pos):
                    state.skip_story()

            elif state.game_state == "intro_menu":
                if INTRO_MENU_BUTTON.collidepoint(mouse_pos) or INTRO_BACK_BUTTON.collidepoint(mouse_pos):
                    state.game_state = "home"
                elif INTRO_HOW_TO_PLAY_BTN.collidepoint(mouse_pos):
                    state.open_info_screen("intro_how_to_play")
                elif INTRO_BUFFS_BTN.collidepoint(mouse_pos):
                    state.open_info_screen("intro_buffs")
                elif INTRO_ENEMIES_BTN.collidepoint(mouse_pos):
                    state.open_info_screen("intro_enemies")
                elif INTRO_STORY_BTN.collidepoint(mouse_pos):
                    state.open_story("prologue", ("state", "intro_menu"))

            elif state.game_state in (
                "intro_how_to_play",
                "intro_buffs",
                "intro_enemies",
                "intro_boss",
            ):
                if INTRO_MENU_BUTTON.collidepoint(mouse_pos):
                    state.game_state = "home"
                elif INTRO_BACK_BUTTON.collidepoint(mouse_pos):
                    if state.game_state == "intro_boss":
                        state.open_info_screen("intro_enemies")
                    else:
                        state.open_info_screen("intro_menu")
                elif state.game_state == "intro_enemies" and BOSS_INFO_BUTTON.collidepoint(mouse_pos):
                    state.open_info_screen("intro_boss")

            elif state.game_state == "stage_select":
                if BACK_BUTTON.collidepoint(mouse_pos):
                    state.game_state = "home"
                for number, rect in STAGE_BUTTONS.items():
                    if rect.collidepoint(mouse_pos):
                        state.begin_stage_with_story(number)

            elif state.game_state == "playing":
                cam_rect = state.get_webcam_rect()
                if cam_rect is not None and cam_rect.collidepoint(mouse_pos):
                    state.cycle_webcam_corner()

            elif state.game_state == "level_up":
                for slot_num, rect in LEVEL_UP_CARD_RECTS.items():
                    if rect.collidepoint(mouse_pos):
                        state.choose_level_up_buff(slot_num)
                        break

            elif state.game_state == "paused":
                state.last_play_tick = pygame.time.get_ticks()
                state.game_state = "playing"

            elif state.game_state == "victory":
                if VICTORY_HOME_BUTTON.collidepoint(mouse_pos):
                    state.save_now()
                    state.game_state = "home"
                else:
                    state.game_state = "stage_select"

            elif state.game_state == "stage_clear":
                if state.selected_stage < 3:
                    state.begin_stage_with_story(state.selected_stage + 1)
                else:
                    state.game_state = "stage_select"

            elif state.game_state == "game_over":
                state.game_state = "stage_select"

    return running


def dieu_khien_di_chuyen(state, hand_data, keys, screen_rect):
    """
    Dieu khien vi tri may bay bang TAY TRAI (hoac ban phim khi khong thay tay trai).
    - Anh xa tam long ban tay trai (0.12..0.88) -> toan bo man hinh game.
    - Co vung chet (deadzone) tranh rung giat.
    - Mat tay trai thi giu nguyen vi tri hien tai, khong tu dua ve goc man hinh.
    """
    move_speed = state.get_player_speed()

    if hand_data.get("left_found") and hand_data.get("left_pos") is not None:
        hx, hy = hand_data["left_pos"]
        # Anh xa vung tay thoai mai [0.12, 0.88] -> [0, 1] de de dang den 4 canh man hinh
        norm_x = max(0.0, min(1.0, (hx - 0.12) / 0.76))
        norm_y = max(0.0, min(1.0, (hy - 0.12) / 0.76))
        target_x = int(norm_x * WIDTH)
        target_y = int(norm_y * HEIGHT)

        dx = target_x - state.player.centerx
        dy = target_y - state.player.centery

        # Deadzone 10px de tranh may bay nhich khi tay gan nhu dung yen
        if math.hypot(dx, dy) >= 10:
            lerp = min(0.42, 0.22 * (move_speed / max(1, state.base_player_speed)))
            step_x = int(dx * lerp)
            step_y = int(dy * lerp)
            if step_x == 0 and abs(dx) >= 10:
                step_x = 1 if dx > 0 else -1
            if step_y == 0 and abs(dy) >= 10:
                step_y = 1 if dy > 0 else -1
            state.player.centerx += step_x
            state.player.centery += step_y
    else:
        # Khong thay tay trai: giu nguyen vi tri hien tai, van cho phep dieu khien ban phim
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            state.player.x -= move_speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            state.player.x += move_speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            state.player.y -= move_speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            state.player.y += move_speed

    state.player.clamp_ip(screen_rect)


def _find_nearest_target(state, x, y):
    """Tim muc tieu gan nhat (quai hoac Boss) cho ten lua tu dan."""
    best_pos = None
    best_dist = float("inf")
    for enemy in state.enemies:
        d = math.hypot(enemy["rect"].centerx - x, enemy["rect"].centery - y)
        if d < best_dist:
            best_dist = d
            best_pos = enemy["rect"].center
    if state.boss is not None:
        d = math.hypot(state.boss.centerx - x, state.boss.centery - y)
        if d < best_dist:
            best_pos = state.boss.center
    return best_pos


def _trigger_lightning(state):
    """Ky nang SET NANG LUONG (3 ngon / E): giat set day chuyen toi da 4 quai gan nhat."""
    cx, cy = state.player.center
    dmg_mult = state.get_laser_damage() / max(0.1, state.base_laser_damage)
    enemy_dmg = round(8.5 * dmg_mult, 2)
    boss_dmg = round(30.0 * dmg_mult, 2)

    # Sap xep quai theo khoang cach tu tau
    targets = sorted(
        state.enemies[:],
        key=lambda e: math.hypot(e["rect"].centerx - cx, e["rect"].centery - cy),
    )[:4]

    points = [(cx, cy - 18)]
    hit_positions = []
    for enemy in targets:
        ex, ey = enemy["rect"].center
        points.append((ex, ey))
        hit_positions.append((ex, ey))
        enemy["hp"] -= enemy_dmg
        if enemy["hp"] <= 0:
            state.destroy_enemy(enemy, explosion_size="medium")
        else:
            state.add_explosion(ex, ey, CYAN, size="small")

    if state.boss is not None:
        bx, by = state.boss.center
        points.append((bx, by))
        hit_positions.append((bx, by))
        state.boss_hp -= boss_dmg
        state.add_ultimate_energy(4.0)
        state.add_explosion(bx, by, CYAN, size="small")

    # Neu khong co quai thi giat tia set len phia tren
    if len(points) == 1:
        points.append((cx, max(40, cy - 260)))

    state.lightning_bolts.append(
        {"points": points, "hits": hit_positions, "life": 22}
    )
    state.show_pickup_banner("KÍCH HOẠT: SÉT NĂNG LƯỢNG!", CYAN)


def _trigger_space_bomb(state):
    """Ky nang BOM KHONG GIAN (4 ngon / Q): song xung kich no toan man, xoa dan dich."""
    cx, cy = state.player.center
    state.energy_blasts.append(
        {
            "x": cx,
            "y": cy,
            "radius": 36,
            "max_radius": 520,
            "speed": 22,
            "alpha": 255,
            "color": PURPLE,
        }
    )

    dmg_mult = state.get_laser_damage() / max(0.1, state.base_laser_damage)
    aoe_enemy_dmg = round(14.0 * dmg_mult, 2)
    aoe_boss_dmg = round(48.0 * dmg_mult, 2)

    for enemy in state.enemies[:]:
        enemy["hp"] -= aoe_enemy_dmg
        if enemy["hp"] <= 0:
            state.destroy_enemy(enemy, explosion_size="large")
        else:
            state.add_explosion(
                enemy["rect"].centerx, enemy["rect"].centery, PURPLE, size="small"
            )

    if state.boss is not None:
        state.boss_hp -= aoe_boss_dmg
        state.add_ultimate_energy(5.0)
        state.add_explosion(state.boss.centerx, state.boss.centery, PURPLE, size="large")

    # Xoa toan bo dan dich tren man hinh
    state.enemy_bullets.clear()
    state.show_pickup_banner("KÍCH HOẠT: BOM KHÔNG GIAN!", PURPLE)


def _trigger_teleport(state, direction, screen_rect):
    """Ky nang DICH CHUYEN (vuot trai/phai / F): dich chuyen tuc thoi & ne dan."""
    old_pos = state.player.center
    tp_dir = -1 if direction < 0 else 1
    state.player.centerx += tp_dir * 185
    state.player.clamp_ip(screen_rect)
    new_pos = state.player.center

    state.teleport_invuln_ms = 450
    state.teleport_effects.append({"x": old_pos[0], "y": old_pos[1], "life": 22})
    state.teleport_effects.append({"x": new_pos[0], "y": new_pos[1], "life": 26})
    dir_label = "TRÁI" if tp_dir < 0 else "PHẢI"
    state.show_pickup_banner(f"DỊCH CHUYỂN SANG {dir_label}!", CYAN)


def _trigger_ultimate(state):
    """ULTIMATE HUY DIET THIEN HA: tieu hao 100% nang luong, tan pha toan man hinh."""
    state.ultimate_energy = 0.0
    state.ultimate_hold_ms = 0

    cx, cy = state.player.center
    state.ultimate_effects.append({"x": cx, "y": cy, "life": 55, "max_life": 55})
    state.energy_blasts.append(
        {
            "x": WIDTH // 2,
            "y": HEIGHT // 2,
            "radius": 40,
            "max_radius": 680,
            "speed": 26,
            "alpha": 255,
            "color": YELLOW,
        }
    )

    dmg_mult = state.get_laser_damage() / max(0.1, state.base_laser_damage)
    ult_enemy_dmg = round(35.0 * dmg_mult, 2)
    ult_boss_dmg = round(120.0 * dmg_mult, 2)

    for enemy in state.enemies[:]:
        enemy["hp"] -= ult_enemy_dmg
        if enemy["hp"] <= 0:
            state.destroy_enemy(enemy, explosion_size="large", grant_ultimate=False)
        else:
            state.add_explosion(
                enemy["rect"].centerx, enemy["rect"].centery, YELLOW, size="large"
            )

    if state.boss is not None:
        bx, by = state.boss.center
        state.boss_hp -= ult_boss_dmg
        state.add_explosion(bx, by, YELLOW, size="boss")
        state.add_explosion(bx - 65, by, CYAN, size="large")
        state.add_explosion(bx + 65, by, PURPLE, size="large")

    state.enemy_bullets.clear()
    state.meteors.clear()
    state.show_pickup_banner("ULTIMATE: HỦY DIỆT THIÊN HÀ!!!", YELLOW, frames=120)


def xu_ly_ky_nang(state, hand_data, keys, now, dt_ms, screen_rect):
    """
    Xu ly toan bo 7 ky nang chien dau tu TAY PHAI (va phim tat du phong):
    1. Xoe 5 ngon / SPACE : Laser kep (0.3s) — nang cap Laser ba nong thanh 3 tia.
    2. Nam tay / C        : Khien nang luong (3s, hoi chieu 10s).
    3. Chum ngon / X      : Ten lua truy duoi (hoi chieu 5s) — nang cap Ten lua doi thanh 2 qua.
    4. Gio 3 ngon / E     : Set nang luong day chuyen (hoi chieu 12s).
    5. Gio 4 ngon / Q     : Bom khong gian toan man (hoi chieu 20s).
    6. Vuot ngang / F     : Dich chuyen trai/phai (hoi chieu 8s).
    7. Ultimate (100%)    : Giu tay phai 1.5s hoac phim R -> Huy diet thien ha.
    """
    # 1. LASER KEP (hoac 3 nong khi co buff triple_shot), hoi chieu 0.3s
    wants_laser = bool(
        (hand_data.get("right_found") and hand_data.get("laser_active"))
        or state.keyboard_shoot
        or keys[pygame.K_SPACE]
    )
    state.laser_firing = wants_laser

    laser_sk = state.skills["laser"]
    if wants_laser and laser_sk["cd_ms"] <= 0:
        dmg = state.get_laser_damage()
        if state.triple_shot_is_active():
            # Buff Laser ba nong: 3 luong dan
            streams = ((-20, -2), (0, 0), (20, 2))
        else:
            # Mac dinh: Laser kep (2 tia song song)
            streams = ((-13, 0), (13, 0))

        for offset_x, vx in streams:
            state.bullets.append(
                {
                    "rect": pygame.Rect(
                        state.player.centerx + offset_x - 6,
                        state.player.top - 22,
                        12,
                        30,
                    ),
                    "vx": vx,
                    "vy": -12,
                    "damage": dmg,
                    "sprite": "laser_blue",
                }
            )
        cd = state.get_skill_cooldown_ms("laser")
        laser_sk["cd_ms"] = cd
        state.last_laser_time = now

    # 2. Tich giu 1.5s tay phai de kich hoat ULTIMATE khi du 100% nang luong
    if state.ultimate_energy >= 100.0:
        if hand_data.get("right_found") and hand_data.get("right_steady"):
            state.ultimate_hold_ms += dt_ms
            if state.ultimate_hold_ms >= state.ultimate_hold_target_ms:
                _trigger_ultimate(state)
        else:
            state.ultimate_hold_ms = max(0, state.ultimate_hold_ms - dt_ms * 2)
    else:
        state.ultimate_hold_ms = 0

    # 3. Cac ky nang kich hoat 1 lan (tu tay phai hoac phim tat C/X/E/Q/F/R)
    requested = []
    if hand_data.get("right_found") and hand_data.get("triggered_skill"):
        requested.append(
            (hand_data["triggered_skill"], hand_data.get("teleport_dir", 0))
        )
    if state.pending_keyboard_skills:
        requested.extend(state.pending_keyboard_skills)
        state.pending_keyboard_skills.clear()

    for skill_name, param in requested:
        if skill_name == "ultimate":
            if state.ultimate_energy >= 100.0:
                _trigger_ultimate(state)
            continue

        sk = state.skills.get(skill_name)
        if sk is None or sk["cd_ms"] > 0:
            continue

        if skill_name == "shield":
            dur = state.get_shield_duration_ms()
            sk["duration_ms"] = dur
            sk["active_ms"] = dur
            sk["cd_ms"] = state.get_skill_cooldown_ms("shield")
            state.show_pickup_banner(f"KHIÊN NĂNG LƯỢNG ({dur // 1000}s)!", CYAN)

        elif skill_name == "missile":
            sk["cd_ms"] = state.get_skill_cooldown_ms("missile")
            offsets = (-16, 16) if state.double_missile_is_active() else (0,)
            for ox in offsets:
                state.rockets.append(
                    {
                        "rect": pygame.Rect(
                            state.player.centerx + ox - 12, state.player.top - 36, 24, 46
                        ),
                        "vx": float(ox) * 0.12,
                        "vy": -9.5,
                        "speed": 9.5,
                    }
                )
            msg = "PHÓNG TÊN LỬA ĐÔI TRUY ĐUỔI!" if len(offsets) == 2 else "PHÓNG TÊN LỬA TRUY ĐUỔI!"
            state.show_pickup_banner(msg, ORANGE)

        elif skill_name == "lightning":
            sk["cd_ms"] = state.get_skill_cooldown_ms("lightning")
            _trigger_lightning(state)

        elif skill_name == "space_bomb":
            sk["cd_ms"] = state.get_skill_cooldown_ms("space_bomb")
            _trigger_space_bomb(state)

        elif skill_name == "teleport":
            sk["cd_ms"] = state.get_skill_cooldown_ms("teleport")
            _trigger_teleport(state, param, screen_rect)


def update_gameplay(state, hand_data, now, screen_rect):
    """Cap nhat toan bo logic khi dang choi (di chuyen tay trai, 7 ky nang tay phai, Wave, Buff, Boss)."""
    if state.last_play_tick <= 0:
        state.last_play_tick = now
    dt_ms = min(100, max(0, now - state.last_play_tick))
    state.last_play_tick = now
    state.update_active_buffs(dt_ms)
    state.update_skills(dt_ms)

    keys = pygame.key.get_pressed()

    # 1. Dieu khien di chuyen bang TAY TRAI (luon uu tien dieu khien di chuyen)
    dieu_khien_di_chuyen(state, hand_data, keys, screen_rect)

    # 2. Quan ly he thong 4 Wave & Canh bao Boss (dung dt_ms tu get_ticks, an toan khi tam dung)
    cfg = state.get_stage_cfg()
    if state.wave_clear_timer_ms > 0:
        state.wave_clear_timer_ms = max(0, state.wave_clear_timer_ms - dt_ms)
        if state.wave_clear_timer_ms == 0:
            state.start_next_wave(now)
    elif state.boss_warning_timer_ms > 0:
        state.boss_warning_timer_ms = max(0, state.boss_warning_timer_ms - dt_ms)
        if state.boss_warning_timer_ms == 0:
            state.create_boss()
    elif not state.boss_active and not state.boss_intro_triggered:
        if (
            state.stage_spawned < cfg["target_kills"]
            and state.stage_kills < cfg["target_kills"]
            and state.wave_spawned < state.wave_target
            and state.count_wave_enemies_alive() < cfg["max_alive"]
            and now - state.last_enemy_time >= cfg["spawn_interval_ms"]
        ):
            state.spawn_single_enemy(now=now)
            state.last_enemy_time = now

    meteor_interval = max(900, 2100 - state.selected_stage * 220)
    if (
        state.wave_clear_timer_ms == 0
        and state.boss_warning_timer_ms == 0
        and now - state.last_meteor_time > meteor_interval
    ):
        state.create_meteor()
        state.last_meteor_time = now

    # 3. Xu ly 7 ky nang chien dau bang TAY PHAI
    xu_ly_ky_nang(state, hand_data, keys, now, dt_ms, screen_rect)

    # Di chuyen dan nguoi choi
    for bullet in state.bullets[:]:
        bullet["rect"].x += bullet.get("vx", 0)
        bullet["rect"].y += bullet.get("vy", -12)
        if (
            bullet["rect"].bottom < 0
            or bullet["rect"].right < 0
            or bullet["rect"].left > WIDTH
        ):
            state.bullets.remove(bullet)

    # Di chuyen ten lua tu tim muc tieu gan nhat (homing missile)
    for rocket in state.rockets[:]:
        rrect = rocket["rect"]
        target = _find_nearest_target(state, rrect.centerx, rrect.centery)
        if target is not None:
            dx = target[0] - rrect.centerx
            dy = target[1] - rrect.centery
            dist = max(1.0, math.hypot(dx, dy))
            desired_vx = (dx / dist) * rocket["speed"]
            desired_vy = (dy / dist) * rocket["speed"]
            rocket["vx"] += (desired_vx - rocket["vx"]) * 0.22
            rocket["vy"] += (desired_vy - rocket["vy"]) * 0.22
        rrect.x += int(round(rocket["vx"]))
        rrect.y += int(round(rocket["vy"]))
        if (
            rrect.bottom < -20
            or rrect.top > HEIGHT + 20
            or rrect.right < -20
            or rrect.left > WIDTH + 20
        ):
            state.rockets.remove(rocket)

    # Di chuyen va hanh vi rieng cho 5 loai quai (Scout, Kamikaze, Shooter, Tank, Elite)
    area_left = 75
    area_right = WIDTH - 220

    for enemy in state.enemies:
        etype = enemy.get("type", "scout")

        if enemy.get("diving"):
            enemy["rect"].x += int(round(enemy["dive_vx"]))
            enemy["rect"].y += int(round(enemy["dive_vy"]))
            if enemy["rect"].top > HEIGHT:
                enemy["diving"] = False
                enemy["rect"].y = -enemy["rect"].height - 10
                enemy["rect"].centerx = max(
                    area_left + 35, min(area_right - 35, enemy["rect"].centerx)
                )
                enemy["dive_ready_time"] = now + random.randint(900, 1600)
        elif enemy["rect"].y < enemy["target_y"]:
            descend = max(2, int(round(enemy["speed"] * 1.4)))
            enemy["rect"].y = min(enemy["target_y"], enemy["rect"].y + descend)
        else:
            step = max(1, int(round(enemy["speed"])))
            enemy["rect"].x += step * enemy["dir"]
            if enemy["rect"].left <= area_left:
                enemy["rect"].left = area_left
                enemy["dir"] = 1
            elif enemy["rect"].right >= area_right:
                enemy["rect"].right = area_right
                enemy["dir"] = -1

            # Kamikaze: toc do cao, nhanh chong lao cam tu vao nguoi choi
            if etype == "kamikaze" and now >= enemy.get("dive_ready_time", 0):
                dx = state.player.centerx - enemy["rect"].centerx
                dy = max(120, state.player.centery - enemy["rect"].centery)
                dist = max(1.0, math.hypot(dx, dy))
                dive_speed = 6.0 * cfg["speed_scale"]
                enemy["diving"] = True
                enemy["dive_vx"] = (dx / dist) * dive_speed
                enemy["dive_vy"] = (dy / dist) * dive_speed

            # Shooter, Tank, Elite: ban dan (Elite ban nhieu dan hinh quat!)
            if (
                enemy.get("can_shoot")
                and now - enemy.get("last_shot_time", 0) >= enemy.get("shot_interval_ms", 1600)
                and len(state.enemy_bullets) < MAX_ENEMY_BULLETS
            ):
                bw, bh = enemy.get("bullet_size", (12, 26))
                multi = enemy.get("multi_shot", 1)
                vx_list = (-2.2, 0.0, 2.2) if multi >= 3 else (0.0,)
                for vx in vx_list:
                    if len(state.enemy_bullets) >= MAX_ENEMY_BULLETS:
                        break
                    state.enemy_bullets.append(
                        {
                            "rect": pygame.Rect(
                                enemy["rect"].centerx - bw // 2,
                                enemy["rect"].bottom,
                                bw,
                                bh,
                            ),
                            "vx": vx,
                            "speed": enemy.get("bullet_speed", 5.5),
                            "damage": enemy.get("bullet_damage", 7),
                            "color": enemy.get("bullet_color", ORANGE),
                            "sprite": enemy.get("bullet_sprite", "laser_red"),
                        }
                    )
                enemy["last_shot_time"] = now

    # Kiem tra va cham voi ke dich
    for enemy in state.enemies[:]:
        if enemy["rect"].colliderect(state.player):
            if not state.shield_is_active():
                collision_dmg = 20 if enemy.get("type") == "kamikaze" else 15
                state.player_hp = max(0, state.player_hp - int(round(collision_dmg * cfg["damage_scale"])))
            state.add_explosion(
                enemy["rect"].centerx, enemy["rect"].centery, enemy["color"], size="medium"
            )
            state.enemies.remove(enemy)
            # Tra lai slot spawn cho Wave & Man de khong bao gio bi ket so luong quai can diet
            if not enemy.get("is_minion", False):
                state.wave_spawned = max(0, state.wave_spawned - 1)
                state.stage_spawned = max(0, state.stage_spawned - 1)
            continue

        hit = False
        for bullet in state.bullets[:]:
            if enemy["rect"].colliderect(bullet["rect"]):
                state.bullets.remove(bullet)
                enemy["hp"] -= bullet["damage"]
                if enemy["hp"] <= 0:
                    state.destroy_enemy(enemy, explosion_size="medium")
                hit = True
                break

        if hit:
            continue

        for rocket in state.rockets[:]:
            if enemy["rect"].colliderect(rocket["rect"]):
                state.rockets.remove(rocket)
                enemy["hp"] -= state.get_missile_damage()
                if enemy["hp"] <= 0:
                    state.destroy_enemy(enemy, explosion_size="large")
                else:
                    state.add_explosion(
                        enemy["rect"].centerx, enemy["rect"].centery, ORANGE, size="small"
                    )
                break

    # Cap nhat vat pham buff roi va kiem tra nguoi choi nhat buff
    for drop in state.buff_drops[:]:
        drop["rect"].y += int(drop["speed"])
        if drop["rect"].top > HEIGHT:
            state.buff_drops.remove(drop)
        elif drop["rect"].colliderect(state.player):
            state.buff_drops.remove(drop)
            state.collect_buff_drop(drop)

    # Cap nhat thien thach va va cham
    for meteor in state.meteors[:]:
        meteor["rect"].y += meteor["speed"]
        if meteor["rect"].top > HEIGHT:
            state.meteors.remove(meteor)
            continue

        if meteor["rect"].colliderect(state.player):
            if not state.shield_is_active():
                state.player_hp = max(0, state.player_hp - 12)
            state.add_explosion(
                meteor["rect"].centerx, meteor["rect"].centery, ORANGE, size="small"
            )
            state.meteors.remove(meteor)
            continue

        for bullet in state.bullets[:]:
            if meteor["rect"].colliderect(bullet["rect"]):
                state.bullets.remove(bullet)
                state.add_explosion(
                    meteor["rect"].centerx, meteor["rect"].centery, ORANGE, size="small"
                )
                state.meteors.remove(meteor)
                state.score += int(round(5 * state.get_score_multiplier()))
                state.add_experience(5)
                break

    # Kiem tra hoan thanh Wave / Man choi / Su kien Boss xuat hien (chi khi HET quai thuong dang song)
    if (
        not state.boss_active
        and not state.boss_intro_triggered
        and state.wave_clear_timer_ms == 0
        and state.boss_warning_timer_ms == 0
        and state.count_wave_enemies_alive() == 0
    ):
        if state.stage_kills >= cfg["target_kills"]:
            if cfg["has_boss"]:
                # Man 3: du 50 quai thuong va het quai song -> tam dung & mo su kien hoi thoai Boss (1 lan duy nhat)
                state.boss_intro_triggered = True
                state.enemy_bullets.clear()
                if state.game_state == "level_up":
                    state.pending_story = ("boss_appearance", ("spawn_boss", None))
                else:
                    state.open_story("boss_appearance", ("spawn_boss", None))
            else:
                # Man 1 (40 quai) & Man 2 (50 quai) hoan thanh -> hoi thoai chuyen man
                state.unlocked_stage = max(state.unlocked_stage, state.selected_stage + 1)
                outro_key = f"stage_{state.selected_stage}_outro"
                if state.game_state == "level_up":
                    state.pending_story = (outro_key, ("state", "stage_clear"))
                else:
                    state.open_story(outro_key, ("state", "stage_clear"))
                state.save_now()
        elif state.wave_kills >= state.wave_target and state.current_wave < state.total_waves:
            state.trigger_wave_completed()

    # ==================== BOSS MAN 3 - 3 GIAI DOAN CHIEN DAU ====================
    if state.boss is not None:
        new_phase = state.get_boss_phase()
        if new_phase != state.boss_phase:
            state.boss_phase = new_phase
            if new_phase == 2:
                state.show_pickup_banner(
                    "DARK EMPEROR - GIAI ĐOẠN 2: ĐẠN QUẠT & TRIỆU HỒI!", ORANGE, frames=110
                )
            elif new_phase == 3:
                state.show_pickup_banner(
                    "DARK EMPEROR - GIAI ĐOẠN 3: CUỒNG NỘ!", RED, frames=120
                )

        boss_speed = {1: 3, 2: 4, 3: 6}[state.boss_phase]
        state.boss.x += boss_speed * state.boss_direction
        if state.boss.right >= WIDTH - 220:
            state.boss.right = WIDTH - 220
            state.boss_direction = -1
        if state.boss.left <= 30:
            state.boss.left = 30
            state.boss_direction = 1

        # Giai doan 1: Ban dan don
        if state.boss_phase == 1:
            if now - state.boss_last_shot >= 950 and len(state.enemy_bullets) < MAX_ENEMY_BULLETS:
                state.enemy_bullets.append(
                    {
                        "rect": pygame.Rect(state.boss.centerx - 11, state.boss.bottom - 8, 22, 46),
                        "vx": 0.0,
                        "speed": 6.5,
                        "damage": 10,
                        "color": RED,
                        "sprite": "boss_laser",
                    }
                )
                state.boss_last_shot = now

        # Giai doan 2: Ban nhieu dan hinh quat + trieu hoi quai nho
        elif state.boss_phase == 2:
            if now - state.boss_last_shot >= 1050 and len(state.enemy_bullets) < MAX_ENEMY_BULLETS:
                for vx in (-3.2, -1.6, 0.0, 1.6, 3.2):
                    if len(state.enemy_bullets) >= MAX_ENEMY_BULLETS:
                        break
                    state.enemy_bullets.append(
                        {
                            "rect": pygame.Rect(
                                state.boss.centerx - 12, state.boss.bottom - 8, 24, 24
                            ),
                            "vx": vx,
                            "speed": 5.5,
                            "damage": 9,
                            "color": ORANGE,
                            "sprite": "boss_projectile",
                        }
                    )
                state.boss_last_shot = now

            if (
                now - state.boss_last_summon >= 5500
                and state.count_boss_minions_alive() < MAX_BOSS_MINIONS
            ):
                for _ in range(2):
                    if state.count_boss_minions_alive() < MAX_BOSS_MINIONS:
                        state.spawn_single_enemy(
                            enemy_type=random.choice(["scout", "kamikaze"]),
                            is_minion=True,
                            now=now,
                        )
                state.boss_last_summon = now

        # Giai doan 3: Tang toc, ban lien tuc + don tan cong manh (3 tia boss_laser)
        else:
            if now - state.boss_last_shot >= 600 and len(state.enemy_bullets) < MAX_ENEMY_BULLETS:
                for vx in (-2.4, 0.0, 2.4):
                    if len(state.enemy_bullets) >= MAX_ENEMY_BULLETS:
                        break
                    state.enemy_bullets.append(
                        {
                            "rect": pygame.Rect(
                                state.boss.centerx - 12, state.boss.bottom - 8, 24, 24
                            ),
                            "vx": vx,
                            "speed": 6.5,
                            "damage": 10,
                            "color": RED,
                            "sprite": "boss_projectile",
                        }
                    )
                state.boss_last_shot = now

            if now - state.boss_last_heavy >= 3000 and len(state.enemy_bullets) < MAX_ENEMY_BULLETS:
                for offset in (-82, 0, 82):
                    if len(state.enemy_bullets) >= MAX_ENEMY_BULLETS:
                        break
                    state.enemy_bullets.append(
                        {
                            "rect": pygame.Rect(
                                state.boss.centerx + offset - 11,
                                state.boss.bottom - 6,
                                22,
                                46,
                            ),
                            "vx": 0.0,
                            "speed": 8.0,
                            "damage": 14,
                            "color": RED,
                            "sprite": "boss_laser",
                        }
                    )
                state.boss_last_heavy = now

        # Kiem tra dan nguoi choi ban trung Boss (+1.5% Ultimate moi phat trung)
        for bullet in state.bullets[:]:
            if state.boss.colliderect(bullet["rect"]):
                state.bullets.remove(bullet)
                state.boss_hp -= bullet["damage"]
                state.add_ultimate_energy(1.5)

        for rocket in state.rockets[:]:
            if state.boss.colliderect(rocket["rect"]):
                state.rockets.remove(rocket)
                state.boss_hp -= state.get_missile_damage()
                state.add_ultimate_energy(4.0)
                state.add_explosion(
                    rocket["rect"].centerx, rocket["rect"].top, ORANGE, size="small"
                )

        if state.boss_hp <= 0:
            bx, by = state.boss.centerx, state.boss.centery
            state.add_explosion(bx, by, RED, size="boss")
            state.add_explosion(bx - 70, by - 15, ORANGE, size="large")
            state.add_explosion(bx + 70, by + 10, ORANGE, size="large")
            state.boss = None
            state.boss_active = False
            state.enemies.clear()
            state.enemy_bullets.clear()
            state.score += int(round(300 * state.get_score_multiplier()))
            # Ha Boss cung cap 100 EXP -> sau do hien thi doan ket cot truyen -> man hinh Victory
            state.add_experience(100)
            if state.game_state == "level_up":
                state.pending_story = ("ending", ("state", "victory"))
            else:
                state.open_story("ending", ("state", "victory"))
            state.save_now()

    # Dan cua quai va Boss (ho tro bay cheo vx cho dan quat)
    for enemy_bullet in state.enemy_bullets[:]:
        enemy_bullet["rect"].x += int(round(enemy_bullet.get("vx", 0.0)))
        enemy_bullet["rect"].y += int(round(enemy_bullet["speed"]))
        if (
            enemy_bullet["rect"].top > HEIGHT
            or enemy_bullet["rect"].right < -20
            or enemy_bullet["rect"].left > WIDTH + 20
        ):
            state.enemy_bullets.remove(enemy_bullet)
        elif enemy_bullet["rect"].colliderect(state.player):
            enemy_bullet_color = enemy_bullet["color"]
            state.enemy_bullets.remove(enemy_bullet)
            if not state.shield_is_active():
                state.player_hp = max(0, state.player_hp - enemy_bullet["damage"])
            state.add_explosion(
                state.player.centerx, state.player.centery, enemy_bullet_color, size="small"
            )

    if state.player_hp <= 0:
        state.save_now()
        state.game_state = "game_over"

    state.update_particles()
