"""
Vong lap dieu khien & gameplay cho ALIEN HUNTER - ABANDONED SPACE STATION:
- Di chuyen bang MediaPipe Tay Trai (LM8) hoac WASD / Mui ten (co va cham tuong, vat can, cua khoa)
- Chien dau co ban: CHI danh thuong (Plasma shot) — KHONG co ky nang, buff, EXP, Level, Boss
- Che do AI Scanner [O]: nhan dien vat the thuc te qua webcam -> Xac nhan thu thap [ENTER / C / Click]
- Tuong tac ban do [E / F / Nam tay phai]: mo cua khoa, thu thap vat pham tai phong,
  sua chua / khoi phuc dien & lien lac, giai cuu phi hanh doan
- 4 dong doi hoat dong thuc te: Security Officer (ban quai), Medical Officer (hoi HP co gioi han),
  Engineer (sua nhanh 50%), Scientist (radar phan tich dinh vi muc tieu)
"""

import math
import pygame

from game.config import (
    AUDIO_MUTE_BUTTON,
    AUDIO_VOL_DOWN_BUTTON,
    AUDIO_VOL_UP_BUTTON,
    BACK_BUTTON,
    CYAN,
    EASY_MODE_CONFIG,
    GAME_OVER_MENU_BUTTON,
    GAME_OVER_RETRY_BUTTON,
    GOLD,
    GREEN,
    HOME_CREW_BUTTON,
    HOME_EXIT_BUTTON,
    HOME_INTRO_BUTTON,
    HOME_PLAY_BUTTON,
    HOME_STAGE_BUTTON,
    HUD_MEDKIT_BUTTON,
    HUD_SCANNER_BUTTON,
    INTRO_BACK_BUTTON,
    INTRO_ENEMIES_BTN,
    INTRO_HOW_TO_PLAY_BTN,
    INTRO_ITEMS_BTN,
    INTRO_MENU_BUTTON,
    INTRO_STORY_BTN,
    LOW_FX_BUTTON,
    MAP_BUTTONS,
    MISSION_CONTINUE_BUTTON,
    MISSION_HOME_BUTTON,
    NORMAL_FIRE_DELAY_MS,
    NORMAL_SHOT_DAMAGE,
    ORANGE,
    PLAYER_MOVE_SPEED,
    RED,
    SCANNER_CLOSE_BUTTON,
    SCANNER_CONFIRM_BUTTON,
    SCANNER_RETRY_BUTTON,
    STORY_CONTINUE_BUTTON,
    STORY_SKIP_BUTTON,
    VICTORY_HOME_BUTTON,
    YELLOW,
)
from game.items_data import CREW_SPECS, MISSION_ITEMS


def _toggle_scanner(state, hand_ctrl, force=None):
    new_val = (not state.scanner_open) if force is None else bool(force)
    state.scanner_open = new_val
    if hand_ctrl is not None:
        hand_ctrl.set_scanner_enabled(new_val)
    if new_val:
        state.set_scanner_feedback("CHẾ ĐỘ SCANNER AI ĐANG BẬT — Đưa vật thể vào trước camera!", CYAN, frames=140)
    else:
        state.last_play_tick = pygame.time.get_ticks()


def _confirm_scanner_collect(state, hand_ctrl, now):
    if hand_ctrl is None:
        state.set_scanner_feedback("Không kết nối được bộ nhận diện camera!", RED, frames=120)
        return False
    ok, item_id, msg = hand_ctrl.confirm_scanned_item(now)
    if ok and item_id:
        state.add_mission_item(item_id, source="scanner")
        state.set_scanner_feedback(msg, GREEN, frames=130)
        return True
    state.set_scanner_feedback(msg, ORANGE, frames=130)
    return False


def _retry_scanner(state, hand_ctrl):
    if hand_ctrl is not None:
        hand_ctrl.retry_object_scan()
    state.set_scanner_feedback("ĐANG THỬ QUÉT LẠI — Đưa vật thể vào giữa camera!", CYAN, frames=110)


def _try_left_open5_pickup(state):
    """
    Tay trai gio DU 5 NGON: nhat 1 vat pham gan nhan vat (pham vi EASY_MODE_CONFIG["pickup_radius"]).
    Neu khong co vat pham gan do -> hien thi thong bao: KHONG CO VAT PHAM GAN BAN.
    """
    if state.station_map is None:
        return False
    px, py = state.player.center
    pickup_radius = EASY_MODE_CONFIG["pickup_radius"]
    nearest = None
    nearest_d = pickup_radius
    for wi in state.world_items:
        if wi["collected"]:
            continue
        d = math.hypot(wi["rect"].centerx - px, wi["rect"].centery - py)
        if d <= nearest_d:
            nearest_d = d
            nearest = wi
    if nearest is None:
        state.show_banner("KHÔNG CÓ VẬT PHẨM GẦN BẠN", ORANGE, frames=85)
        state.add_floating_text(px, state.player.top - 14, "KHÔNG CÓ VẬT PHẨM GẦN BẠN", ORANGE)
        return False
    nearest["collected"] = True
    state.add_mission_item(nearest["item_id"], source="station")
    return True


def _try_interact_world(state, now):
    """Tuong tac [E / F / Nam tay phai] voi Cua khoa, Vat pham phong, Tram sua chua & Buong giai cuu."""
    smap = state.station_map
    if smap is None:
        return False

    px, py = state.player.center
    has_engineer = "engineer" in state.rescued_crew
    reach = 82 if has_engineer else 68

    # 1. Thu thap vat pham dat tai toa do phong
    item_reach = max(reach, EASY_MODE_CONFIG["pickup_radius"])
    for wi in state.world_items:
        if wi["collected"]:
            continue
        if math.hypot(wi["rect"].centerx - px, wi["rect"].centery - py) <= item_reach:
            wi["collected"] = True
            state.add_mission_item(wi["item_id"], source="station")
            return True

    # 2. Mo cua an ninh khoa
    for door in smap.doors:
        if not door["locked"]:
            continue
        dcx, dcy = smap.get_door_center(door)
        if math.hypot(dcx - px, dcy - py) <= reach + 24:
            if door.get("requires_item"):
                req_item, req_qty = door["requires_item"]
                if state.get_item_progress_count(req_item) >= req_qty:
                    door["locked"] = False
                    state.show_banner(f"ĐÃ MỞ KHÓA: {door['name']}!", GREEN, frames=110)
                    state.play_sfx("item_pickup", min_gap_ms=80)
                    return True
                iname = MISSION_ITEMS[req_item]["name"]
                state.show_banner(f"CẦN {req_qty} {iname} ĐỂ MỞ {door['name'].upper()}!", ORANGE, frames=100)
                return False
            elif door.get("requires_repair"):
                rep_id = door["requires_repair"]
                if rep_id in state.map_completed_repairs:
                    door["locked"] = False
                    state.show_banner(f"ĐÃ MỞ KHÓA: {door['name']}!", GREEN, frames=110)
                    return True
                state.show_banner("HÃY KHÔI PHỤC HỆ THỐNG TRẠM TRƯỚC KHI MỞ CỬA NÀY!", ORANGE, frames=105)
                return False

    # 3. Giai cuu phi hanh doan tai buong cuu ho
    for pod in smap.crew_pods:
        cid = pod["crew_id"]
        if cid in state.map_rescued_crew:
            continue
        cx, cy = pod["pos"]
        if math.hypot(cx - px, cy - py) <= reach + 14:
            req_door_id = pod.get("requires_door_open")
            if req_door_id:
                d_obj = smap.get_door_by_id(req_door_id)
                if d_obj and d_obj["locked"]:
                    state.show_banner("HÃY MỞ CỬA PHONG TỎA TRƯỚC KHI GIẢI CỨU!", ORANGE, frames=95)
                    return False
            if pod.get("requires_repair") and not any(t["completed"] for t in smap.terminals):
                state.show_banner("CẦN KHÔI PHỤC HỆ THỐNG TRẠM TRƯỚC KHI MỞ BUỒNG CỨU HỘ!", ORANGE, frames=100)
                return False
            # Kiem tra co quai vat dung sat buong cuu ho khong
            for en in state.enemies:
                if math.hypot(en["rect"].centerx - cx, en["rect"].centery - cy) <= 100:
                    state.show_banner("HÃY TIÊU DIỆT QUÁI VẬT GẦN BUỒNG CỨU HỘ TRƯỚC!", RED, frames=95)
                    return False
            state.rescue_crew_member(cid)
            return True

    # 4. Kiem tra neu dang dung gan tram sua chua nhung thieu vat pham
    for term in smap.terminals:
        if term["completed"]:
            continue
        tx, ty = term["pos"]
        if math.hypot(tx - px, ty - py) <= reach + 18:
            missing = []
            for req_id, req_qty in term["requires_items"].items():
                cur = state.get_item_progress_count(req_id)
                if cur < req_qty:
                    missing.append(f"{req_qty - cur} {MISSION_ITEMS[req_id]['name']}")
            if missing:
                state.show_banner(f"THIẾU VẬT PHẨM: {', '.join(missing)}!", ORANGE, frames=110)
            else:
                state.show_banner(f"ĐANG SỬA CHỮA {term['name']} — Đứng yên tại trạm...", CYAN, frames=80)
            return True
    return False


def handle_events(state, events, display, hand_ctrl=None):
    running = True
    now = pygame.time.get_ticks()

    for event in events:
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.VIDEORESIZE:
            display.handle_resize(event.w, event.h)
        elif event.type == pygame.MOUSEWHEEL:
            if state.game_state in ("intro_how_to_play", "intro_items", "intro_enemies"):
                state.scroll_info(-event.y * 42)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_F11 or (event.key == pygame.K_RETURN and (event.mod & pygame.KMOD_ALT)):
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
            if event.key == pygame.K_F9:
                low = state.toggle_low_fx()
                state.show_banner("GIẢM HIỆU ỨNG: BẬT" if low else "GIẢM HIỆU ỨNG: TẮT", CYAN, frames=60)
                continue
            if event.key == pygame.K_LEFTBRACKET and state.audio is not None:
                vol = state.audio.change_volume(-0.1)
                state.show_banner(f"ÂM LƯỢNG: {int(vol * 100)}%", CYAN, frames=45)
                continue
            if event.key == pygame.K_RIGHTBRACKET and state.audio is not None:
                vol = state.audio.change_volume(0.1)
                state.show_banner(f"ÂM LƯỢNG: {int(vol * 100)}%", CYAN, frames=45)
                continue

            if event.key == pygame.K_ESCAPE:
                if state.game_state == "playing" and state.scanner_open:
                    _toggle_scanner(state, hand_ctrl, force=False)
                elif state.game_state == "story":
                    state.skip_story()
                elif state.game_state in ("intro_how_to_play", "intro_items", "intro_enemies"):
                    state.open_info_screen("intro_menu")
                elif state.game_state in (
                    "intro_menu",
                    "crew_status",
                    "map_select",
                    "playing",
                    "paused",
                    "mission_completed",
                    "victory",
                    "game_over",
                ):
                    if state.scanner_open:
                        _toggle_scanner(state, hand_ctrl, force=False)
                    state.save_now()
                    state.game_state = "home"
                    state.sync_bgm()
                else:
                    state.save_now()
                    running = False
                continue

            if state.game_state == "story":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    state.advance_story()
                continue

            if state.game_state in ("intro_how_to_play", "intro_items", "intro_enemies"):
                if event.key == pygame.K_DOWN:
                    state.scroll_info(48)
                elif event.key == pygame.K_UP:
                    state.scroll_info(-48)
                elif event.key == pygame.K_PAGEDOWN:
                    state.scroll_info(180)
                elif event.key == pygame.K_PAGEUP:
                    state.scroll_info(-180)
                continue

            if state.game_state == "playing":
                if event.key in (pygame.K_o, pygame.K_TAB):
                    _toggle_scanner(state, hand_ctrl)
                    continue
                if state.scanner_open:
                    if event.key in (pygame.K_RETURN, pygame.K_c):
                        _confirm_scanner_collect(state, hand_ctrl, now)
                    elif event.key == pygame.K_r:
                        _retry_scanner(state, hand_ctrl)
                    continue
                if event.key == pygame.K_p:
                    state.game_state = "paused"
                    continue
                if event.key == pygame.K_SPACE:
                    state.keyboard_shoot = True
                elif event.key in (pygame.K_e, pygame.K_f):
                    _try_interact_world(state, now)
                elif event.key == pygame.K_m:
                    state.use_medical_kit()
                elif event.key == pygame.K_h:
                    _try_manual_medic_heal(state)
            elif state.game_state == "paused":
                if event.key == pygame.K_p:
                    state.last_play_tick = now
                    state.game_state = "playing"
            elif state.game_state == "home":
                if event.key == pygame.K_RETURN:
                    state.begin_map_with_story(min(state.unlocked_map, state.selected_map))
                elif event.key == pygame.K_m and state.audio is not None:
                    state.audio.toggle_mute()
            elif state.game_state == "map_select":
                key_map = {pygame.K_1: 1, pygame.K_2: 2, pygame.K_3: 3}
                if event.key in key_map:
                    mid = key_map[event.key]
                    if mid <= state.unlocked_map:
                        state.begin_map_with_story(mid)
                    else:
                        state.show_banner(f"HOÀN THÀNH MÀN {mid - 1} ĐỂ MỞ KHÓA MÀN {mid}!", ORANGE, frames=90)
                elif event.key == pygame.K_RETURN:
                    state.begin_map_with_story(min(state.unlocked_map, state.selected_map))
            elif state.game_state == "mission_completed":
                if event.key == pygame.K_RETURN:
                    _advance_after_mission_completed(state)
            elif state.game_state == "game_over":
                if event.key == pygame.K_RETURN:
                    state.retry_current_map()
            elif state.game_state == "victory":
                if event.key == pygame.K_RETURN:
                    state.game_state = "map_select"

        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_SPACE:
                state.keyboard_shoot = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mp = display.window_to_canvas(event.pos)
            if state.game_state == "home":
                if state.audio is not None and AUDIO_MUTE_BUTTON.collidepoint(mp):
                    state.audio.toggle_mute()
                elif state.audio is not None and AUDIO_VOL_DOWN_BUTTON.collidepoint(mp):
                    state.audio.change_volume(-0.1)
                elif state.audio is not None and AUDIO_VOL_UP_BUTTON.collidepoint(mp):
                    state.audio.change_volume(0.1)
                elif LOW_FX_BUTTON.collidepoint(mp):
                    state.toggle_low_fx()
                elif HOME_PLAY_BUTTON.collidepoint(mp):
                    state.begin_map_with_story(min(state.unlocked_map, state.selected_map))
                elif HOME_STAGE_BUTTON.collidepoint(mp):
                    state.game_state = "map_select"
                elif HOME_CREW_BUTTON.collidepoint(mp):
                    state.game_state = "crew_status"
                elif HOME_INTRO_BUTTON.collidepoint(mp):
                    state.open_info_screen("intro_menu")
                elif HOME_EXIT_BUTTON.collidepoint(mp):
                    state.save_now()
                    running = False
            elif state.game_state == "crew_status":
                if BACK_BUTTON.collidepoint(mp):
                    state.game_state = "home"
            elif state.game_state == "map_select":
                if BACK_BUTTON.collidepoint(mp):
                    state.game_state = "home"
                for mid, rect in MAP_BUTTONS.items():
                    if rect.collidepoint(mp):
                        if mid <= state.unlocked_map:
                            state.begin_map_with_story(mid)
                        else:
                            state.show_banner(f"HOÀN THÀNH MÀN {mid - 1} ĐỂ MỞ KHÓA MÀN {mid}!", ORANGE, frames=90)
                        break
            elif state.game_state == "story":
                if STORY_CONTINUE_BUTTON.collidepoint(mp):
                    state.advance_story()
                elif STORY_SKIP_BUTTON.collidepoint(mp):
                    state.skip_story()
            elif state.game_state == "intro_menu":
                if INTRO_MENU_BUTTON.collidepoint(mp) or INTRO_BACK_BUTTON.collidepoint(mp):
                    state.game_state = "home"
                elif INTRO_HOW_TO_PLAY_BTN.collidepoint(mp):
                    state.open_info_screen("intro_how_to_play")
                elif INTRO_ITEMS_BTN.collidepoint(mp):
                    state.open_info_screen("intro_items")
                elif INTRO_ENEMIES_BTN.collidepoint(mp):
                    state.open_info_screen("intro_enemies")
                elif INTRO_STORY_BTN.collidepoint(mp):
                    state.open_story("prologue", ("state", "intro_menu"))
            elif state.game_state in ("intro_how_to_play", "intro_items", "intro_enemies"):
                if INTRO_MENU_BUTTON.collidepoint(mp):
                    state.game_state = "home"
                elif INTRO_BACK_BUTTON.collidepoint(mp):
                    state.open_info_screen("intro_menu")
            elif state.game_state == "playing":
                if state.scanner_open:
                    if SCANNER_CONFIRM_BUTTON.collidepoint(mp):
                        _confirm_scanner_collect(state, hand_ctrl, now)
                    elif SCANNER_RETRY_BUTTON.collidepoint(mp):
                        _retry_scanner(state, hand_ctrl)
                    elif SCANNER_CLOSE_BUTTON.collidepoint(mp):
                        _toggle_scanner(state, hand_ctrl, force=False)
                else:
                    cam_rect = state.get_webcam_rect()
                    if HUD_SCANNER_BUTTON.collidepoint(mp):
                        _toggle_scanner(state, hand_ctrl)
                    elif HUD_MEDKIT_BUTTON.collidepoint(mp):
                        state.use_medical_kit()
                    elif cam_rect is not None and cam_rect.collidepoint(mp):
                        state.cycle_webcam_corner()
            elif state.game_state == "paused":
                state.last_play_tick = now
                state.game_state = "playing"
            elif state.game_state == "mission_completed":
                if MISSION_CONTINUE_BUTTON.collidepoint(mp):
                    _advance_after_mission_completed(state)
                elif MISSION_HOME_BUTTON.collidepoint(mp):
                    state.game_state = "home"
            elif state.game_state == "victory":
                if VICTORY_HOME_BUTTON.collidepoint(mp):
                    state.game_state = "home"
                else:
                    state.game_state = "map_select"
            elif state.game_state == "game_over":
                if GAME_OVER_RETRY_BUTTON.collidepoint(mp):
                    state.retry_current_map()
                elif GAME_OVER_MENU_BUTTON.collidepoint(mp):
                    state.save_now()
                    state.game_state = "home"
                    state.sync_bgm()

    return running


def _advance_after_mission_completed(state):
    mid = state.station_map.id if state.station_map is not None else state.selected_map
    if mid < 3:
        state.begin_map_with_story(mid + 1)
    else:
        state.open_story("ending", ("state", "victory"))


def _try_manual_medic_heal(state):
    if "medical_officer" not in state.rescued_crew:
        return False
    if state.medic_heals_left <= 0:
        state.show_banner("MEDICAL OFFICER ĐÃ HẾT LƯỢT HỖ TRỢ TRONG MÀN NÀY!", ORANGE, frames=75)
        return False
    if state.medic_cooldown_ms > 0:
        sec = max(1, int((state.medic_cooldown_ms + 999) // 1000))
        state.show_banner(f"MEDICAL OFFICER ĐANG CHUẨN BỊ ({sec}s)!", CYAN, frames=60)
        return False
    heal_amt = EASY_MODE_CONFIG["medic_ally_heal_hp"]
    max_h = EASY_MODE_CONFIG["medic_ally_max_heals"]
    if state.heal_player(heal_amt, label=f"MEDICAL OFFICER +{heal_amt} HP!"):
        state.medic_heals_left -= 1
        state.medic_cooldown_ms = EASY_MODE_CONFIG["medic_ally_cooldown_ms"]
        state.show_banner(f"MEDICAL OFFICER HỒI +{heal_amt} HP (Còn {state.medic_heals_left}/{max_h} lượt)!", GREEN, frames=85)
        return True
    return False


def _move_player(state, hand_data, keys, dt_ms):
    """Di chuyen theo delta time (on dinh moi FPS) bang 1 ngon tro tay trai hoac WASD."""
    smap = state.station_map
    if smap is None:
        return
    dt_sec = max(0.0, min(0.06, dt_ms / 1000.0))
    step_px = PLAYER_MOVE_SPEED * dt_sec
    prev_x, prev_y = state.player.centerx, state.player.centery
    dx = 0.0
    dy = 0.0

    if hand_data.get("left_found"):
        vx, vy = hand_data.get("left_move", (0.0, 0.0))
        mag = math.hypot(vx, vy)
        if mag > 0.01:
            if mag > 1.0:
                vx /= mag
                vy /= mag
            dx, dy = vx * step_px, vy * step_px
    else:
        kx = (1.0 if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) else 0.0) - (1.0 if (keys[pygame.K_LEFT] or keys[pygame.K_a]) else 0.0)
        ky = (1.0 if (keys[pygame.K_DOWN] or keys[pygame.K_s]) else 0.0) - (1.0 if (keys[pygame.K_UP] or keys[pygame.K_w]) else 0.0)
        if kx != 0.0 or ky != 0.0:
            kmag = math.hypot(kx, ky)
            dx = (kx / kmag) * step_px
            dy = (ky / kmag) * step_px

    if dx != 0.0 or dy != 0.0:
        smap.move_rect_with_collision(state.player, dx, dy)
        dist = max(1e-4, math.hypot(dx, dy))
        state.player_facing = (dx / dist, dy / dist)

    mdx = state.player.centerx - prev_x
    mdy = state.player.centery - prev_y
    state.set_player_move_anim(mdx, mdy)


def _find_nearest_visible_enemy(state, origin_pos, max_range=430.0):
    smap = state.station_map
    ox, oy = origin_pos
    best = None
    best_d = max_range
    for enemy in state.enemies:
        ex, ey = enemy["rect"].center
        d = math.hypot(ex - ox, ey - oy)
        if d < best_d and (smap is None or smap.has_line_of_sight((ox, oy), (ex, ey))):
            best_d = d
            best = enemy
    return best


def _handle_normal_attack(state, hand_data, keys, now):
    """
    CHI ban sung Plasma khi:
    - Tay phai gio DU 5 NGON (hand_data["right_fire"] == True), HOAC
    - Nguoi choi giu phim du phong SPACE.
    Khong bao gio tu dong ban khi ha ngon tay (<5 ngon) hoac khi khong nhan dien tay phai!
    """
    right_fire = bool(hand_data.get("right_fire", False))
    manual = bool(state.keyboard_shoot or keys[pygame.K_SPACE])
    should_fire = right_fire or manual
    state.auto_attack_firing = should_fire

    if should_fire and (now - state.last_fire_time >= NORMAL_FIRE_DELAY_MS):
        target = _find_nearest_visible_enemy(state, state.player.center, max_range=440.0)
        if target is not None:
            tx, ty = target["rect"].center
            aim_dx = tx - state.player.centerx
            aim_dy = ty - state.player.centery
            dist = max(1e-4, math.hypot(aim_dx, aim_dy))
            state.player_facing = (aim_dx / dist, aim_dy / dist)
        else:
            aim_dx, aim_dy = state.player_facing

        if state.bullet_mgr.spawn_player_bullet(
            state,
            state.player.centerx,
            state.player.centery,
            aim_dx,
            aim_dy,
            NORMAL_SHOT_DAMAGE,
            owner="player",
            effects=state.effects,
        ):
            state.last_fire_time = now
            state.play_sfx("plasma_shot", min_gap_ms=110)
            if state.player_anim is not None and state.player_anim.current_state not in ("hit", "death"):
                state.player_anim.play_once("shoot")


def _update_enemies(state, now, dt_ms):
    smap = state.station_map
    px, py = state.player.center

    for enemy in state.enemies:
        enemy["anim_ms"] += dt_ms
        if enemy["hit_flash_ms"] > 0:
            enemy["hit_flash_ms"] = max(0, enemy["hit_flash_ms"] - dt_ms)
        if enemy.get("white_flash_ms", 0) > 0:
            enemy["white_flash_ms"] = max(0, enemy["white_flash_ms"] - dt_ms)
        if enemy["attack_anim_ms"] > 0:
            enemy["attack_anim_ms"] = max(0, enemy["attack_anim_ms"] - dt_ms)

        ex, ey = enemy["rect"].center
        dx = px - ex
        dy = py - ey
        dist = math.hypot(dx, dy)

        if dist <= enemy["aggro_range"] and (smap is None or smap.has_line_of_sight((ex, ey), (px, py))):
            if dist > enemy["attack_range"] - 6:
                mv_x = (dx / max(1.0, dist)) * enemy["speed"]
                mv_y = (dy / max(1.0, dist)) * enemy["speed"]
                smap.move_rect_with_collision(enemy["rect"], mv_x, mv_y)
            else:
                if now - enemy["last_attack_ms"] >= enemy["attack_cooldown_ms"]:
                    enemy["last_attack_ms"] = now
                    enemy["attack_anim_ms"] = 360
                    state.damage_player(enemy["damage"])

            # Alien Tank co kha nang ban cau nang luong tam xa
            if enemy["can_shoot"] and dist > 95 and now - enemy["last_shot_ms"] >= enemy["shot_interval_ms"]:
                enemy["last_shot_ms"] = now
                enemy["attack_anim_ms"] = 420
                state.bullet_mgr.spawn_enemy_bullet(
                    state, ex, ey, dx, dy, enemy["bullet_speed"], enemy["bullet_damage"]
                )
                state.play_sfx("alien_attack", min_gap_ms=220)
        else:
            # Tuan tra nhe quanh khu vuc phong
            enemy["patrol_angle"] += dt_ms * 0.0012
            hx, hy = enemy["home"]
            tx = hx + math.cos(enemy["patrol_angle"]) * 38
            ty = hy + math.sin(enemy["patrol_angle"]) * 38
            pdx, pdy = tx - ex, ty - ey
            pdist = math.hypot(pdx, pdy)
            if pdist > 6:
                spd = enemy["speed"] * 0.45
                smap.move_rect_with_collision(enemy["rect"], (pdx / pdist) * spd, (pdy / pdist) * spd)


def _update_allies(state, now, dt_ms):
    """4 dong doi phi hanh doan thuc su hoat dong & ho tro chien dau/hoi mau/sua chua/phan tich."""
    smap = state.station_map
    if state.medic_cooldown_ms > 0:
        state.medic_cooldown_ms = max(0, state.medic_cooldown_ms - dt_ms)

    for ally in state.allies:
        cid = ally["crew_id"]
        ox, oy = ally["offset"]
        target_x = state.player.centerx + ox
        target_y = state.player.centery + oy
        ax, ay = ally["rect"].center
        dx, dy = target_x - ax, target_y - ay
        dist = math.hypot(dx, dy)
        if dist > 26:
            ally_spd = min(PLAYER_MOVE_SPEED * (dt_ms / 1000.0) * 0.92, dist * 0.16)
            smap.move_rect_with_collision(ally["rect"], (dx / dist) * ally_spd, (dy / dist) * ally_spd)

        # 1. SECURITY OFFICER: Tu dong ban ho tro tan cong quai vat gan nguoi choi
        if cid == "security_officer" and (now - ally["last_action_ms"] >= 950):
            target = _find_nearest_visible_enemy(state, ally["rect"].center, max_range=360.0)
            if target is not None:
                tx, ty = target["rect"].center
                state.bullet_mgr.spawn_player_bullet(
                    state,
                    ally["rect"].centerx,
                    ally["rect"].centery,
                    tx - ally["rect"].centerx,
                    ty - ally["rect"].centery,
                    16.0,
                    owner="security_officer",
                    effects=state.effects,
                )
                ally["last_action_ms"] = now
                state.play_sfx("plasma_shot", min_gap_ms=160)

        # 2. MEDICAL OFFICER: Tu dong hoi HP khi mau <= 75% (theo gioi han EASY_MODE_CONFIG)
        elif cid == "medical_officer":
            if state.player_hp <= int(state.player_max_hp * 0.75) and state.medic_heals_left > 0 and state.medic_cooldown_ms == 0:
                heal_amt = EASY_MODE_CONFIG["medic_ally_heal_hp"]
                max_h = EASY_MODE_CONFIG["medic_ally_max_heals"]
                if state.heal_player(heal_amt, label=f"MEDICAL OFFICER +{heal_amt} HP!"):
                    state.medic_heals_left -= 1
                    state.medic_cooldown_ms = EASY_MODE_CONFIG["medic_ally_cooldown_ms"]
                    state.show_banner(
                        f"MEDICAL OFFICER ĐÃ HỒI +{heal_amt} HP (Còn {state.medic_heals_left}/{max_h} lượt)!", GREEN, frames=90
                    )


def _update_terminals_and_prompts(state, dt_ms):
    smap = state.station_map
    if smap is None:
        return
    px, py = state.player.center
    has_engineer = "engineer" in state.rescued_crew
    reach = 82 if has_engineer else 68
    prompt = ""

    # 1. Tu dong mo cua khoa khi dung gan neu da du dieu kien + hien thi goi y
    for door in smap.doors:
        if not door["locked"]:
            continue
        dcx, dcy = smap.get_door_center(door)
        if math.hypot(dcx - px, dcy - py) <= reach + 24:
            if door.get("requires_item"):
                req_id, req_qty = door["requires_item"]
                iname = MISSION_ITEMS[req_id]["name"]
                if state.get_item_progress_count(req_id) >= req_qty:
                    prompt = f"[E] MỞ KHÓA {door['name'].upper()} (Dùng {iname})"
                else:
                    prompt = f"CỬA KHÓA — Cần {req_qty} {iname} (Tìm trong phòng hoặc quét AI [O])"
            elif door.get("requires_repair"):
                prompt = f"CỬA PHONG TỎA — Hãy khôi phục hệ thống trạm để mở khóa"

    # 2. Goi y thu thap vat pham tai phong (pham vi rong EASY_MODE_CONFIG["prompt_radius"])
    prompt_r = EASY_MODE_CONFIG["prompt_radius"]
    for wi in state.world_items:
        if wi["collected"]:
            continue
        if math.hypot(wi["rect"].centerx - px, wi["rect"].centery - py) <= prompt_r:
            spec = MISSION_ITEMS[wi["item_id"]]
            prompt = f"GẦN VẬT PHẨM! [TAY TRÁI 5 NGÓN / E] NHẶT {spec['name']} ({spec['vn_name']})"
            break

    # 3. Tien trinh sua chua / khoi phuc dien & lien lac tai Terminal (Engineer tang toc 2x!)
    for term in smap.terminals:
        if term["completed"]:
            continue
        tx, ty = term["pos"]
        if math.hypot(tx - px, ty - py) <= reach + 16:
            ready = all(state.get_item_progress_count(k) >= v for k, v in term["requires_items"].items())
            if ready:
                speed_mult = 2.0 if has_engineer else 1.0
                term["progress_ms"] = min(term["duration_ms"], term["progress_ms"] + dt_ms * speed_mult)
                pct = int(round((term["progress_ms"] / float(term["duration_ms"])) * 100))
                eng_note = " (ENGINEER x2 TỐC ĐỘ!)" if has_engineer else ""
                prompt = f"ĐANG KHÔI PHỤC {term['name']}: {pct}%{eng_note}"
                if term["progress_ms"] >= term["duration_ms"]:
                    term["completed"] = True
                    state.map_completed_repairs.add(term["id"])
                    if term.get("unlocks_door"):
                        d_obj = smap.get_door_by_id(term["unlocks_door"])
                        if d_obj:
                            d_obj["locked"] = False
                    state.show_banner(f"HOÀN TẤT: {term['name']}! CỬA CỨU HỘ ĐÃ MỞ!", GOLD, frames=140)
                    state.play_sfx("recovery", min_gap_ms=100)
            else:
                missing = [
                    f"{v - state.get_item_progress_count(k)} {MISSION_ITEMS[k]['name']}"
                    for k, v in term["requires_items"].items()
                    if state.get_item_progress_count(k) < v
                ]
                prompt = f"{term['name']} — Thiếu: {', '.join(missing)}"

    # 4. Goi y giai cuu phi hanh doan
    for pod in smap.crew_pods:
        cid = pod["crew_id"]
        if cid in state.map_rescued_crew:
            continue
        cx, cy = pod["pos"]
        if math.hypot(cx - px, cy - py) <= reach + 14:
            cname = CREW_SPECS[cid]["name"]
            prompt = f"[E] KÍCH HOẠT GIẢI CỨU {cname}!"

    state.nearby_prompt = prompt


def update_gameplay(state, hand_data, now, hand_ctrl=None, sprites=None):
    if state.last_play_tick <= 0:
        state.last_play_tick = now
    dt_ms = min(80, max(0, now - state.last_play_tick))
    state.last_play_tick = now

    state.left_hand_status = hand_data.get("left_status", "CHƯA THẤY TAY TRÁI (WASD)")
    state.right_hand_status = hand_data.get("right_status", "NGỪNG BẮN (KHÔNG THẤY TAY PHẢI)")
    state.scanner_summary = hand_data.get("object_scan") or {}

    # Khi che do AI Scanner dang mo: tam dung quai vat de nguoi choi quet & xac nhan vat the thoai mai
    if state.scanner_open:
        state.update_particles()
        return

    if state.player_dead_timer_ms > 0:
        state.player_dead_timer_ms = max(0, state.player_dead_timer_ms - dt_ms)
        if state.player_anim is not None:
            state.player_anim.update(dt_ms)
        state.effects.update(dt_ms, sprites=sprites)
        state.update_particles()
        if state.player_dead_timer_ms == 0:
            state.save_now()
            state.game_state = "game_over"
        return

    if state.player_invuln_ms > 0:
        state.player_invuln_ms = max(0, state.player_invuln_ms - dt_ms)

    keys = pygame.key.get_pressed()

    # 1. Di chuyen nguoi choi theo delta time (Tay trai 1 ngon tro / WASD) + va cham ban do
    _move_player(state, hand_data, keys, dt_ms)

    # 2. Tay trai gio du 5 ngon -> nhat 1 vat pham gan nhan vat (hoac bao KHONG CO VAT PHAM GAN BAN)
    if hand_data.get("left_pickup_triggered"):
        _try_left_open5_pickup(state)

    # 3. Tay phai gio du 5 ngon -> ban sung Plasma lien tuc (<5 ngon hoac mat tay -> ngung ban)
    _handle_normal_attack(state, hand_data, keys, now)

    if state.player_anim is not None:
        state.player_anim.update(dt_ms)

    # 4. Cap nhat dan, sinh dot quai co nghi, 3 loai quai, 4 dong doi, tram sua chua & camera
    state.update_monster_spawns(now)
    state.bullet_mgr.update(dt_ms, state, state.effects)
    _update_enemies(state, now, dt_ms)
    _update_allies(state, now, dt_ms)
    _update_terminals_and_prompts(state, dt_ms)
    state.update_camera()
    state.effects.update(dt_ms, sprites=sprites)
    state.update_particles()

    # 5. Kiem tra dieu kien hoan thanh nhiem vu (CHI chuyen MISSION COMPLETED khi du 100%)
    state.check_mission_completed()
