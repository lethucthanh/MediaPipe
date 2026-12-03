# ==========================================================
# CHIEN BINH KHONG GIAN - PHIEN BAN VUOT AI + LEN CAP
# Python 3.11 | Pygame | OpenCV | MediaPipe
#
# Trang chu -> Chon man -> Choi -> Hoan thanh man
# Man 1: ha 10 quai
# Man 2: ha 15 quai
# Man 3: ha 20 quai, sau do danh Boss cuoi
#
# Webcam:
# - Di chuyen long ban tay: dieu khien tau
# - Xoe ban tay: ban laser
# - Nam tay: bat khien
# - Chum ngon cai va ngon tro: ban ten lua
# - Hai ngon tay: tam dung / tiep tuc
#
# Ban phim:
# - WASD / mui ten: di chuyen
# - SPACE: ban laser
# - X: ban ten lua
# - C: bat khien
# - P: tam dung
# - ESC: ve trang chu
# - 1, 2, 3, 4, 5: chon buff khi len cap
# ==========================================================

import os
import subprocess
import sys


def _ensure_venv_python():
    """Neu chay bang Python chua cai thu vien, tu dong chay lai bang .venv311."""
    try:
        import pygame  # noqa: F401
        import cv2  # noqa: F401
        import mediapipe  # noqa: F401
        return
    except ModuleNotFoundError:
        pass

    base_dir = os.path.dirname(os.path.abspath(__file__))
    venv_python = os.path.join(base_dir, ".venv311", "Scripts", "python.exe")
    current_python = os.path.abspath(sys.executable)

    if os.path.exists(venv_python) and os.path.normcase(current_python) != os.path.normcase(venv_python):
        result = subprocess.run([venv_python, os.path.abspath(__file__), *sys.argv[1:]])
        sys.exit(result.returncode)


_ensure_venv_python()

import pygame

from game.config import FPS
from game.display import DisplayManager
from game.gameplay import handle_events, update_gameplay
from game.hand_controller import HandController, nhan_dien_hai_tay
from game.renderer import Renderer
from game.state import GameState


def main():
    pygame.init()
    display = DisplayManager()
    clock = pygame.time.Clock()

    hand_ctrl = HandController()
    state = GameState()
    renderer = Renderer(display.canvas)

    running = True
    try:
        while running:
            clock.tick(FPS)
            now = pygame.time.get_ticks()

            is_level_up = state.game_state == "level_up"
            level_before_events = state.level
            hand_data = nhan_dien_hai_tay(hand_ctrl, now, level_up_mode=is_level_up)

            running = handle_events(state, pygame.event.get(), display)

            # Neu nguoi choi vua chon nang cap bang chuot / phim 1, 2, 3 thi khoa hold tay trai
            if is_level_up and (state.game_state != "level_up" or state.level != level_before_events):
                hand_ctrl.reset_level_up_hold(lock=True)

            state.update_stars()
            if state.game_state == "playing":
                update_gameplay(
                    state,
                    hand_data,
                    now,
                    display.canvas.get_rect(),
                )
            elif state.game_state == "level_up":
                # Chon nang cap bang tay trai gio 1, 2 hoac 3 ngon (giu du 0.6s, khong kich hoat tay phai)
                left_choice = hand_data.get("left_level_choice", 0)
                if left_choice in (1, 2, 3):
                    state.choose_level_up_buff(left_choice)
            elif state.game_state == "story":
                state.update_story(now)

            mouse_canvas_pos = display.window_to_canvas(pygame.mouse.get_pos())
            renderer.render(state, hand_ctrl, mouse_pos=mouse_canvas_pos)
            display.present()
    finally:
        state.save_now()
        hand_ctrl.close()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    main()
