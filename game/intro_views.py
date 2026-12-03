"""
Cac ham ve giao dien Gioi Thieu (3 muc lon + trang chi tiet Boss)
va he thong Cot Truyen (chu chay tu tu, nut Tiep Tuc / Bo Qua).
"""

import math
import pygame

from game.buffs import ALL_BUFF_IDS, BUFF_DEFINITIONS
from game.config import (
    BLUE,
    BOSS_INFO_BUTTON,
    CYAN,
    GREEN,
    HEIGHT,
    INTRO_BACK_BUTTON,
    INTRO_BUFFS_BTN,
    INTRO_ENEMIES_BTN,
    INTRO_HOW_TO_PLAY_BTN,
    INTRO_MENU_BUTTON,
    INTRO_STORY_BTN,
    MUTED,
    ORANGE,
    PANEL,
    PURPLE,
    RED,
    STORY_CONTINUE_BUTTON,
    STORY_SKIP_BUTTON,
    WHITE,
    WIDTH,
    YELLOW,
)
from game.story_data import (
    BOSS_GUIDE_INFO,
    ENEMY_GUIDE_LIST,
    SKILL_GUIDE_LIST,
    STORY_CHAPTERS,
)


def _wrap_text(font, text, max_width):
    """Tach chuoi tieng Viet thanh nhieu dong vua khit chieu rong max_width."""
    words = str(text).split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else f"{current} {word}"
        if font.size(trial)[0] <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _draw_page_header(renderer, title, mouse_pos, show_back=True):
    """Ve thanh tieu de chung gom nut QUAY LAI, tieu de va nut VE MENU."""
    mp = mouse_pos or (-1, -1)
    header_bar = pygame.Rect(0, 0, WIDTH, 80)
    bg = pygame.Surface((WIDTH, 80), pygame.SRCALPHA)
    bg.fill((10, 14, 38, 230))
    renderer.screen.blit(bg, (0, 0))
    pygame.draw.line(renderer.screen, CYAN, (0, 80), (WIDTH, 80), 2)

    if show_back:
        renderer.draw_button(
            INTRO_BACK_BUTTON,
            "QUAY LẠI",
            hovered=INTRO_BACK_BUTTON.collidepoint(mp),
        )
    renderer.draw_button(
        INTRO_MENU_BUTTON,
        "VỀ MENU",
        hovered=INTRO_MENU_BUTTON.collidepoint(mp),
    )
    renderer.draw_center(title, 41, CYAN, renderer.font)


def _draw_scrollbar(renderer, viewport, scroll_y, max_scroll):
    """Ve thanh cuon doc khi noi dung dai hon khung nhin."""
    if max_scroll <= 0:
        return
    track = pygame.Rect(viewport.right - 10, viewport.y + 4, 8, viewport.height - 8)
    pygame.draw.rect(renderer.screen, (28, 36, 68), track, border_radius=4)
    total_h = viewport.height + max_scroll
    thumb_h = max(32, int(track.height * (viewport.height / total_h)))
    ratio = scroll_y / max_scroll
    thumb_y = track.y + int((track.height - thumb_h) * ratio)
    thumb = pygame.Rect(track.x, thumb_y, track.width, thumb_h)
    pygame.draw.rect(renderer.screen, CYAN, thumb, border_radius=4)


def _draw_scroll_hint(renderer, max_scroll):
    if max_scroll > 0:
        renderer.draw_center(
            "Cuộn bằng con lăn chuột hoặc phím Mũi tên Lên / Xuống",
            HEIGHT - 16,
            MUTED,
            renderer.tiny_font,
        )


# ====================================================================
# 1. MAN HINH CHINH CUA MUC GIOI THIEU
# ====================================================================
def draw_intro_menu(renderer, state, mouse_pos=None):
    """Man hinh trung tam GIỚI THIỆU GAME - CHIẾN BINH KHÔNG GIAN voi 3 muc lon."""
    mp = mouse_pos or (-1, -1)
    _draw_page_header(
        renderer, "GIỚI THIỆU GAME - CHIẾN BINH KHÔNG GIAN", mp, show_back=False
    )

    renderer.draw_center(
        "Chọn mục bạn muốn xem thông tin chi tiết về trò chơi",
        138,
        WHITE,
        renderer.small_font,
    )

    menu_items = [
        (
            INTRO_HOW_TO_PLAY_BTN,
            "1. CÁCH CHƠI VÀ SỬ DỤNG KỸ NĂNG",
            "Điều khiển 2 tay MediaPipe & thông số 7 kỹ năng",
            "buff_triple_shot",
            CYAN,
        ),
        (
            INTRO_BUFFS_BTN,
            "2. THÔNG TIN CÁC BUFF",
            "Danh sách đầy đủ tất cả Buff, chỉ số & cách nhận",
            "buff_exp_star",
            PURPLE,
        ),
        (
            INTRO_ENEMIES_BTN,
            "3. THÔNG TIN QUÁI VÀ BOSS",
            "Chỉ số 5 loại quái & trang chi tiết Boss Dark Emperor",
            "scout",
            RED,
        ),
        (
            INTRO_STORY_BTN,
            "XEM LẠI CỐT TRUYỆN MỞ ĐẦU",
            "CHIẾN BINH KHÔNG GIAN - CUỘC CHIẾN CUỐI CÙNG",
            "player_ship",
            YELLOW,
        ),
    ]

    for rect, title, sub, icon_name, accent in menu_items:
        hovered = rect.collidepoint(mp)
        card = rect.move(0, -3) if hovered else rect
        fill = (28, 46, 98) if hovered else (16, 26, 62)
        border = YELLOW if hovered else accent

        pygame.draw.rect(renderer.screen, fill, card, border_radius=14)
        pygame.draw.rect(renderer.screen, border, card, 3 if hovered else 2, border_radius=14)

        renderer.draw_buff_icon(
            icon_name, (card.x + 38, card.centery), max_size=38, fallback_color=accent
        )
        renderer.draw_text(
            title, card.x + 74, card.y + 10, YELLOW if hovered else WHITE, renderer.small_bold
        )
        renderer.draw_text(sub, card.x + 74, card.y + 34, MUTED, renderer.tiny_font)

    renderer.draw_center(
        "Nhấn ESC hoặc nút VỀ MENU để quay lại trang chủ",
        HEIGHT - 36,
        MUTED,
        renderer.small_font,
    )


# ====================================================================
# 2. MUC CACH CHOI VA SU DUNG KY NANG
# ====================================================================
def draw_how_to_play(renderer, state, mouse_pos=None):
    """Trang huong dan dieu khien 2 tay va bang thong so chinh xac 7 ky nang."""
    _draw_page_header(renderer, "CÁCH CHƠI VÀ SỬ DỤNG KỸ NĂNG", mouse_pos, show_back=True)

    viewport = pygame.Rect(32, 92, WIDTH - 64, HEIGHT - 122)
    pygame.draw.rect(renderer.screen, (10, 15, 36), viewport, border_radius=12)
    pygame.draw.rect(renderer.screen, (45, 75, 130), viewport, 2, border_radius=12)

    # Tinh tong chieu cao noi dung de cap nhat thanh cuon
    ctrl_box_h = 92
    card_h = 114
    gap = 12
    content_h = 16 + ctrl_box_h + 16 + len(SKILL_GUIDE_LIST) * (card_h + gap) + 12
    state.info_max_scroll = max(0, content_h - viewport.height)
    state.info_scroll_y = max(0, min(state.info_max_scroll, state.info_scroll_y))

    renderer.screen.set_clip(viewport)
    cur_y = viewport.y + 14 - state.info_scroll_y

    # Hop tong quan dieu khien 2 tay
    ctrl_rect = pygame.Rect(viewport.x + 16, cur_y, viewport.width - 42, ctrl_box_h)
    pygame.draw.rect(renderer.screen, (18, 30, 72), ctrl_rect, border_radius=10)
    pygame.draw.rect(renderer.screen, CYAN, ctrl_rect, 2, border_radius=10)
    renderer.draw_text(
        "ĐIỀU KHIỂN HAI BÀN TAY MEDIAPIPE (KÈM PHÍM TẮT DỰ PHÒNG)",
        ctrl_rect.x + 16,
        ctrl_rect.y + 10,
        YELLOW,
        renderer.small_bold,
    )
    renderer.draw_text(
        "• TAY TRÁI (Khung xương Xanh Dương): Di chuyển phi thuyền theo vị trí lòng bàn tay (hoặc WASD / Mũi tên).",
        ctrl_rect.x + 16,
        ctrl_rect.y + 36,
        CYAN,
        renderer.tiny_bold,
    )
    renderer.draw_text(
        "• TAY PHẢI (Khung xương Đỏ): Thực hiện 7 cử chỉ để kích hoạt kỹ năng chiến đấu (phím SPACE, C, X, E, Q, F, R).",
        ctrl_rect.x + 16,
        ctrl_rect.y + 58,
        WHITE,
        renderer.tiny_bold,
    )
    cur_y += ctrl_box_h + 16

    # Danh sach 7 ky nang voi thong so chinh xac tu code
    for sk in SKILL_GUIDE_LIST:
        card = pygame.Rect(viewport.x + 16, cur_y, viewport.width - 42, card_h)
        if card.bottom >= viewport.top - 10 and card.top <= viewport.bottom + 10:
            pygame.draw.rect(renderer.screen, (16, 24, 58), card, border_radius=10)
            pygame.draw.rect(renderer.screen, sk["color"], card, 2, border_radius=10)

            icon_c = (card.x + 42, card.centery)
            halo = pygame.Surface((62, 62), pygame.SRCALPHA)
            pygame.draw.circle(halo, (*sk["color"], 50), (31, 31), 29)
            pygame.draw.circle(halo, (*sk["color"], 140), (31, 31), 27, 2)
            renderer.screen.blit(halo, halo.get_rect(center=icon_c))
            renderer.draw_buff_icon(
                sk["icon"], icon_c, max_size=40, fallback_color=sk["color"]
            )

            tx = card.x + 86
            renderer.draw_text(sk["name"], tx, card.y + 8, YELLOW, renderer.small_bold)
            renderer.draw_text(sk["gesture"], tx + 295, card.y + 9, sk["color"], renderer.tiny_bold)
            renderer.draw_text(sk["desc"], tx, card.y + 32, WHITE, renderer.tiny_font)
            renderer.draw_text(
                f"Sát thương: {sk['damage']}", tx, card.y + 52, ORANGE, renderer.tiny_bold
            )
            renderer.draw_text(
                f"Hồi chiêu: {sk['cooldown']}   |   Duy trì: {sk['duration']}",
                tx,
                card.y + 72,
                CYAN,
                renderer.tiny_font,
            )
            renderer.draw_text(
                f"Điều kiện: {sk['condition']}", tx, card.y + 91, GREEN, renderer.tiny_font
            )
        cur_y += card_h + gap

    renderer.screen.set_clip(None)
    _draw_scrollbar(renderer, viewport, state.info_scroll_y, state.info_max_scroll)
    _draw_scroll_hint(renderer, state.info_max_scroll)


# ====================================================================
# 3. MUC THONG TIN CAC BUFF (DOC TRUC TIEP TU BUFF_DEFINITIONS)
# ====================================================================
def draw_buff_info(renderer, state, mouse_pos=None):
    """Hien thi toan bo Buff hien co trong code duoi dang luoi the co the cuon."""
    _draw_page_header(renderer, "THÔNG TIN CÁC BUFF", mouse_pos, show_back=True)

    viewport = pygame.Rect(32, 92, WIDTH - 64, HEIGHT - 122)
    pygame.draw.rect(renderer.screen, (10, 15, 36), viewport, border_radius=12)
    pygame.draw.rect(renderer.screen, (45, 75, 130), viewport, 2, border_radius=12)

    cols = 2
    card_w = (viewport.width - 54) // 2
    card_h = 132
    gap_x = 14
    gap_y = 12
    rows = (len(ALL_BUFF_IDS) + cols - 1) // cols
    content_h = 18 + rows * (card_h + gap_y) + 12

    state.info_max_scroll = max(0, content_h - viewport.height)
    state.info_scroll_y = max(0, min(state.info_max_scroll, state.info_scroll_y))

    renderer.screen.set_clip(viewport)
    start_y = viewport.y + 14 - state.info_scroll_y

    for idx, buff_id in enumerate(ALL_BUFF_IDS):
        spec = BUFF_DEFINITIONS[buff_id]
        r_i, c_i = divmod(idx, cols)
        cx = viewport.x + 14 + c_i * (card_w + gap_x)
        cy = start_y + r_i * (card_h + gap_y)
        card = pygame.Rect(cx, cy, card_w, card_h)

        if card.bottom < viewport.top - 10 or card.top > viewport.bottom + 10:
            continue

        pygame.draw.rect(renderer.screen, (16, 24, 58), card, border_radius=10)
        pygame.draw.rect(renderer.screen, spec["color"], card, 2, border_radius=10)

        icon_c = (card.x + 38, card.y + 44)
        halo = pygame.Surface((58, 58), pygame.SRCALPHA)
        pygame.draw.circle(halo, (*spec["color"], 48), (29, 29), 27)
        pygame.draw.circle(halo, (*spec["color"], 135), (29, 29), 25, 2)
        renderer.screen.blit(halo, halo.get_rect(center=icon_c))
        renderer.draw_buff_icon(
            spec["icon"], icon_c, max_size=38, fallback_color=spec["color"]
        )

        tx = card.x + 76
        renderer.draw_text(spec["name"], tx, card.y + 8, YELLOW, renderer.small_bold)
        renderer.draw_text(spec["desc"], tx, card.y + 30, WHITE, renderer.tiny_font)
        renderer.draw_text(
            f"Chỉ số: {spec['stat_first']}", tx, card.y + 50, GREEN, renderer.tiny_bold
        )
        renderer.draw_text(
            f"Cộng dồn: {spec['stat_stack']}", tx, card.y + 69, CYAN, renderer.tiny_font
        )
        renderer.draw_text(
            spec["duration_text"], tx, card.y + 88, ORANGE, renderer.tiny_font
        )
        renderer.draw_text(
            "Cách nhận: Lên cấp (Level Up) hoặc nhặt từ quái (20%)",
            card.x + 14,
            card.y + 109,
            MUTED,
            renderer.tiny_font,
        )

    renderer.screen.set_clip(None)
    _draw_scrollbar(renderer, viewport, state.info_scroll_y, state.info_max_scroll)
    _draw_scroll_hint(renderer, state.info_max_scroll)


# ====================================================================
# 4. MUC THONG TIN QUAI VA NUT MO TRANG BOSS
# ====================================================================
def draw_enemy_info(renderer, state, mouse_pos=None):
    """Hien thi 5 loai quai trong code va nut mo trang thong tin rieng cua Boss cuoi."""
    mp = mouse_pos or (-1, -1)
    _draw_page_header(renderer, "THÔNG TIN QUÁI VÀ BOSS", mp, show_back=True)

    viewport = pygame.Rect(32, 92, WIDTH - 64, HEIGHT - 180)
    pygame.draw.rect(renderer.screen, (10, 15, 36), viewport, border_radius=12)
    pygame.draw.rect(renderer.screen, (45, 75, 130), viewport, 2, border_radius=12)

    card_h = 114
    gap = 12
    content_h = 16 + len(ENEMY_GUIDE_LIST) * (card_h + gap) + 12
    state.info_max_scroll = max(0, content_h - viewport.height)
    state.info_scroll_y = max(0, min(state.info_max_scroll, state.info_scroll_y))

    renderer.screen.set_clip(viewport)
    cur_y = viewport.y + 14 - state.info_scroll_y

    for en in ENEMY_GUIDE_LIST:
        card = pygame.Rect(viewport.x + 16, cur_y, viewport.width - 42, card_h)
        if card.bottom >= viewport.top - 10 and card.top <= viewport.bottom + 10:
            pygame.draw.rect(renderer.screen, (16, 24, 58), card, border_radius=10)
            pygame.draw.rect(renderer.screen, en["color"], card, 2, border_radius=10)

            icon_c = (card.x + 54, card.centery)
            if en["key"] == "elite":
                halo = pygame.Surface((82, 82), pygame.SRCALPHA)
                pygame.draw.circle(halo, (255, 210, 60, 55), (41, 41), 39)
                pygame.draw.circle(halo, (255, 215, 70, 175), (41, 41), 37, 2)
                renderer.screen.blit(halo, halo.get_rect(center=icon_c))
            sprite = renderer.sprites.get(en["sprite"])
            if sprite is not None:
                renderer.screen.blit(sprite, sprite.get_rect(center=icon_c))
            else:
                pygame.draw.circle(renderer.screen, en["color"], icon_c, 24)

            tx = card.x + 112
            renderer.draw_text(en["name"], tx, card.y + 8, YELLOW, renderer.small_bold)
            renderer.draw_text(
                f"Độ khó: {en['difficulty']}   |   Thưởng: {en['exp']}",
                tx + 280,
                card.y + 10,
                GREEN,
                renderer.tiny_bold,
            )
            renderer.draw_text(f"Máu: {en['hp']}", tx, card.y + 32, CYAN, renderer.tiny_font)
            renderer.draw_text(
                f"Sát thương: {en['damage']}   |   Tốc độ: {en['speed']}",
                tx,
                card.y + 54,
                ORANGE,
                renderer.tiny_font,
            )
            renderer.draw_text(
                f"Cách tấn công: {en['attack']}", tx, card.y + 78, WHITE, renderer.tiny_font
            )
        cur_y += card_h + gap

    renderer.screen.set_clip(None)
    _draw_scrollbar(renderer, viewport, state.info_scroll_y, state.info_max_scroll)

    # Nut rieng mo trang thong tin BOSS CUOI: DARK EMPEROR
    renderer.draw_button(
        BOSS_INFO_BUTTON,
        "XEM CHI TIẾT BOSS CUỐI: DARK EMPEROR",
        hovered=BOSS_INFO_BUTTON.collidepoint(mp),
    )


# ====================================================================
# 5. TRANG THONG TIN RIENG CUA BOSS CUOI (DARK EMPEROR)
# ====================================================================
def draw_boss_info(renderer, state, mouse_pos=None):
    """Trang thong tin chi tiet rieng cho Boss cuoi DARK EMPEROR."""
    _draw_page_header(renderer, "THÔNG TIN BOSS CUỐI - DARK EMPEROR", mouse_pos, show_back=True)

    viewport = pygame.Rect(32, 92, WIDTH - 64, HEIGHT - 122)
    pygame.draw.rect(renderer.screen, (14, 12, 34), viewport, border_radius=12)
    pygame.draw.rect(renderer.screen, RED, viewport, 2, border_radius=12)

    content_h = 690
    state.info_max_scroll = max(0, content_h - viewport.height)
    state.info_scroll_y = max(0, min(state.info_max_scroll, state.info_scroll_y))

    renderer.screen.set_clip(viewport)
    cur_y = viewport.y + 16 - state.info_scroll_y

    # Hinh anh Boss lon + ten + thanh mau minh hoa 3 giai doan
    hero_box = pygame.Rect(viewport.x + 18, cur_y, viewport.width - 46, 212)
    pygame.draw.rect(renderer.screen, (26, 12, 38), hero_box, border_radius=12)
    pygame.draw.rect(renderer.screen, ORANGE, hero_box, 2, border_radius=12)

    boss_sprite = renderer.sprites.get(BOSS_GUIDE_INFO["sprite"])
    if boss_sprite is not None:
        renderer.screen.blit(
            boss_sprite, boss_sprite.get_rect(center=(hero_box.centerx, hero_box.y + 76))
        )
    else:
        pygame.draw.polygon(
            renderer.screen,
            PURPLE,
            [(hero_box.centerx, hero_box.y + 20), (hero_box.centerx - 90, hero_box.y + 110), (hero_box.centerx + 90, hero_box.y + 110)],
        )

    renderer.draw_center(
        BOSS_GUIDE_INFO["name"], hero_box.y + 150, YELLOW, renderer.font, center_x=hero_box.centerx
    )
    renderer.draw_center(
        BOSS_GUIDE_INFO["difficulty"],
        hero_box.y + 174,
        ORANGE,
        renderer.tiny_bold,
        center_x=hero_box.centerx,
    )

    # Thanh mau Boss minh hoa 600 HP co vach chia 3 giai doan
    bar_w = 420
    bar_x = hero_box.centerx - bar_w // 2
    bar_y = hero_box.y + 188
    renderer.draw_bar(bar_x, bar_y, bar_w, 16, 600, 600, RED)
    for frac in (0.33, 0.66):
        vx = bar_x + int(bar_w * frac)
        pygame.draw.line(renderer.screen, YELLOW, (vx, bar_y), (vx, bar_y + 16), 2)
    renderer.draw_text("600 / 600 HP (3 Giai đoạn)", bar_x + bar_w + 10, bar_y, WHITE, renderer.tiny_bold)

    cur_y += 226

    # 3 Giai doan chien dau
    renderer.draw_text(
        "CÁC GIAI ĐOẠN CHIẾN ĐẤU & KỸ NĂNG TẤN CÔNG:",
        viewport.x + 22,
        cur_y,
        CYAN,
        renderer.small_bold,
    )
    cur_y += 26
    for phase_title, p_col, p_desc in BOSS_GUIDE_INFO["phases"]:
        pbox = pygame.Rect(viewport.x + 18, cur_y, viewport.width - 46, 56)
        pygame.draw.rect(renderer.screen, (20, 24, 56), pbox, border_radius=8)
        pygame.draw.rect(renderer.screen, p_col, pbox, 2, border_radius=8)
        renderer.draw_text(phase_title, pbox.x + 14, pbox.y + 6, p_col, renderer.tiny_bold)
        renderer.draw_text(p_desc, pbox.x + 14, pbox.y + 28, WHITE, renderer.tiny_font)
        cur_y += 64

    # Diem yeu & cach ne don
    tips_box = pygame.Rect(viewport.x + 18, cur_y + 4, viewport.width - 46, 110)
    pygame.draw.rect(renderer.screen, (14, 34, 58), tips_box, border_radius=10)
    pygame.draw.rect(renderer.screen, GREEN, tips_box, 2, border_radius=10)
    renderer.draw_text("ĐIỂM YẾU & CÁCH NÉ ĐÒN:", tips_box.x + 14, tips_box.y + 8, GREEN, renderer.small_bold)
    ty = tips_box.y + 34
    for tip in BOSS_GUIDE_INFO["tips"]:
        renderer.draw_text(f"• {tip}", tips_box.x + 16, ty, WHITE, renderer.tiny_font)
        ty += 23
    cur_y += 126

    # Phan thuong khi danh bai
    rew_box = pygame.Rect(viewport.x + 18, cur_y, viewport.width - 46, 54)
    pygame.draw.rect(renderer.screen, (36, 28, 14), rew_box, border_radius=10)
    pygame.draw.rect(renderer.screen, YELLOW, rew_box, 2, border_radius=10)
    renderer.draw_text("PHẦN THƯỞNG KHI ĐÁNH BẠI:", rew_box.x + 14, rew_box.y + 6, YELLOW, renderer.tiny_bold)
    renderer.draw_text(BOSS_GUIDE_INFO["rewards"], rew_box.x + 14, rew_box.y + 28, WHITE, renderer.tiny_font)

    renderer.screen.set_clip(None)
    _draw_scrollbar(renderer, viewport, state.info_scroll_y, state.info_max_scroll)
    _draw_scroll_hint(renderer, state.info_max_scroll)


# ====================================================================
# 6. HE THONG HIEN THI COT TRUYEN (CHU CHAY TU TU + TIEP TUC / BO QUA)
# ====================================================================
def draw_story(renderer, state, hand_ctrl=None, mouse_pos=None):
    """Hien thi hoi thoai cot truyen (ho tro hieu ung canh bao do & rung nhe khi Boss xuat hien)."""
    mp = mouse_pos or (-1, -1)
    chapter = STORY_CHAPTERS.get(state.story_chapter, STORY_CHAPTERS["prologue"])
    slides = chapter["slides"]
    idx = max(0, min(len(slides) - 1, state.story_slide_idx))
    speaker, portrait_key, full_text = slides[idx]
    is_boss_warn = bool(chapter.get("boss_warning_style", False))

    ticks = pygame.time.get_ticks()
    shake_x, shake_y = 0, 0

    if is_boss_warn:
        # Hien thi canh chien dau dang tam dung phia sau + lam toi nen + hieu ung canh bao do & rung nhe
        if hand_ctrl is not None:
            renderer.draw_playing(state, hand_ctrl)
        pulse_alpha = 185 + int(22 * math.sin(ticks * 0.012))
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        veil.fill((36, 4, 10, pulse_alpha))
        renderer.screen.blit(veil, (0, 0))

        # Vien canh bao do nhap nhay quanh toan man hinh
        border_col = RED if (ticks // 220) % 2 == 0 else ORANGE
        pygame.draw.rect(renderer.screen, border_col, (6, 6, WIDTH - 12, HEIGHT - 12), 5, border_radius=10)

        # Rung man hinh nhe
        shake_x = int(4 * math.sin(ticks * 0.045))
        shake_y = int(3 * math.cos(ticks * 0.055))

    # Tieu de chuong cot truyen phia tren
    title_col = (RED if (ticks // 240) % 2 == 0 else YELLOW) if is_boss_warn else YELLOW
    sub_col = ORANGE if is_boss_warn else CYAN
    renderer.draw_center(chapter["title"], 78 + shake_y, title_col, renderer.font, center_x=WIDTH // 2 + shake_x)
    renderer.draw_center(chapter["subtitle"], 112 + shake_y, sub_col, renderer.small_bold, center_x=WIDTH // 2 + shake_x)

    # Khung minh hoa nhan vat / tau khong gian noi bat o giua
    stage_box = pygame.Rect(WIDTH // 2 - 220 + shake_x, 146 + shake_y, 440, 185)
    pygame.draw.rect(
        renderer.screen, (34, 10, 22) if is_boss_warn else (14, 22, 54), stage_box, border_radius=16
    )
    pygame.draw.rect(
        renderer.screen, RED if is_boss_warn else CYAN, stage_box, 3 if is_boss_warn else 2, border_radius=16
    )

    bob = int(5 * math.sin(ticks * 0.004))
    portrait = renderer.sprites.get(portrait_key)
    if portrait is not None:
        renderer.screen.blit(
            portrait,
            portrait.get_rect(center=(stage_box.centerx, stage_box.centery - 6 + bob)),
        )
    else:
        pygame.draw.circle(
            renderer.screen,
            RED if is_boss_warn else CYAN,
            (stage_box.centerx, stage_box.centery + bob),
            36,
            3,
        )

    # Khung hoi thoai Pixel Art phia duoi
    dialog_box = pygame.Rect(90 + shake_x // 2, 356 + shake_y // 2, WIDTH - 180, 204)
    pygame.draw.rect(
        renderer.screen, (24, 10, 24) if is_boss_warn else (12, 18, 48), dialog_box, border_radius=14
    )
    pygame.draw.rect(
        renderer.screen, RED if is_boss_warn else YELLOW, dialog_box, 3, border_radius=14
    )

    # The ten nguoi noi
    name_w = max(210, renderer.small_bold.size(speaker)[0] + 32)
    name_tag = pygame.Rect(dialog_box.x + 22, dialog_box.y - 18, name_w, 34)
    pygame.draw.rect(
        renderer.screen, (110, 20, 32) if is_boss_warn else (26, 62, 118), name_tag, border_radius=8
    )
    pygame.draw.rect(
        renderer.screen, ORANGE if is_boss_warn else CYAN, name_tag, 2, border_radius=8
    )
    renderer.draw_center(
        speaker, name_tag.centery, YELLOW, renderer.small_bold, center_x=name_tag.centerx
    )

    # Hieu ung chu chay tu tu (typewriter)
    visible_n = min(len(full_text), int(state.story_char_count))
    shown_text = full_text[:visible_n]
    if visible_n < len(full_text) and (ticks // 250) % 2 == 0:
        shown_text += "_"

    lines = _wrap_text(renderer.font, shown_text, dialog_box.width - 52)
    ly = dialog_box.y + 34
    for line in lines[:4]:
        renderer.draw_text(line, dialog_box.x + 26, ly, WHITE, renderer.font)
        ly += 34

    # Chi bao trang hoi thoai (vi du: 1 / 4)
    renderer.draw_text(
        f"Hội thoại {idx + 1} / {len(slides)}",
        dialog_box.right - 140,
        dialog_box.bottom - 28,
        MUTED,
        renderer.tiny_bold,
    )

    # Nut TIEP TUC va BO QUA
    next_label = "TIẾP TỤC" if visible_n < len(full_text) or idx + 1 < len(slides) else "CHIẾN ĐẤU!" if is_boss_warn else "BẮT ĐẦU"
    renderer.draw_button(
        STORY_CONTINUE_BUTTON,
        next_label,
        hovered=STORY_CONTINUE_BUTTON.collidepoint(mp),
    )
    renderer.draw_button(
        STORY_SKIP_BUTTON,
        "BỎ QUA",
        hovered=STORY_SKIP_BUTTON.collidepoint(mp),
    )
    renderer.draw_center(
        "Nhấn ENTER / SPACE để tiếp tục • Nhấn ESC để bỏ qua",
        HEIGHT - 28,
        MUTED,
        renderer.tiny_font,
    )
