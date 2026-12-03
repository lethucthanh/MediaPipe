import os
import sys

import pygame

if __package__ in (None, ""):
    _PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if _PROJECT_ROOT not in sys.path:
        sys.path.insert(0, _PROJECT_ROOT)

from game.config import BLACK, HEIGHT, WIDTH, WINDOW_TITLE


class DisplayManager:
    """Quan ly cua so phong to/thu nho, toan man hinh va quy doi toa do chuot."""

    MIN_WIDTH = 500
    MIN_HEIGHT = 350

    def __init__(self):
        self.windowed_size = (WIDTH, HEIGHT)
        self.is_fullscreen = False
        self.window = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
        pygame.display.set_caption(WINDOW_TITLE)

        # Khung ve logic co dinh (WIDTH x HEIGHT) roi scale muot ra cua so that
        self.canvas = pygame.Surface((WIDTH, HEIGHT))
        self.scale = 1.0
        self.offset_x = 0
        self.offset_y = 0
        self.scaled_size = (WIDTH, HEIGHT)
        self.update_viewport()

    def update_viewport(self):
        win_w, win_h = self.window.get_size()
        if win_w <= 0 or win_h <= 0:
            return
        self.scale = min(win_w / WIDTH, win_h / HEIGHT)
        scaled_w = max(1, int(WIDTH * self.scale))
        scaled_h = max(1, int(HEIGHT * self.scale))
        self.scaled_size = (scaled_w, scaled_h)
        self.offset_x = (win_w - scaled_w) // 2
        self.offset_y = (win_h - scaled_h) // 2

    def handle_resize(self, width, height):
        if self.is_fullscreen:
            return
        clamped_w = max(self.MIN_WIDTH, width)
        clamped_h = max(self.MIN_HEIGHT, height)
        self.windowed_size = (clamped_w, clamped_h)
        self.update_viewport()

    def toggle_fullscreen(self):
        if not self.is_fullscreen:
            self.windowed_size = self.window.get_size()
            self.is_fullscreen = True
            self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.is_fullscreen = False
            self.window = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
        self.update_viewport()

    def resize_by_factor(self, factor):
        """Phong to/thu nho cua so nhanh bang phim +/- khi o che do cua so."""
        if self.is_fullscreen:
            return
        cur_w, cur_h = self.window.get_size()
        info = pygame.display.Info()
        max_w = max(WIDTH, info.current_w - 40) if info.current_w > 0 else 1920
        max_h = max(HEIGHT, info.current_h - 80) if info.current_h > 0 else 1080

        new_w = max(self.MIN_WIDTH, min(max_w, int(cur_w * factor)))
        new_h = max(self.MIN_HEIGHT, min(max_h, int(cur_h * factor)))
        self.windowed_size = (new_w, new_h)
        self.window = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
        self.update_viewport()

    def window_to_canvas(self, pos):
        """Chuyen toa do chuot tu cua so thuc sang toa do khung game (WIDTH x HEIGHT)."""
        wx, wy = pos
        if self.scale <= 0:
            return (0, 0)
        cx = int((wx - self.offset_x) / self.scale)
        cy = int((wy - self.offset_y) / self.scale)
        return (cx, cy)

    def present(self):
        """Scale khung game ra cua so hien tai (giu dung ty le) va hien thi."""
        self.update_viewport()
        self.window.fill(BLACK)
        if self.scaled_size == (WIDTH, HEIGHT):
            self.window.blit(self.canvas, (self.offset_x, self.offset_y))
        else:
            scaled = pygame.transform.smoothscale(self.canvas, self.scaled_size)
            self.window.blit(scaled, (self.offset_x, self.offset_y))
        pygame.display.flip()


if __name__ == "__main__":
    from chien_binh_khong_gian import main

    main()
