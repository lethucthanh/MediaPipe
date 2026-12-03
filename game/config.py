import pygame

# Cau hinh man hinh va toc do khung hinh
WIDTH, HEIGHT = 1000, 700
FPS = 60
WINDOW_TITLE = "CHIEN BINH KHONG GIAN"

# Cau hinh khung webcam (co the doi goc bang phim V hoac click vao khung cam)
WEBCAM_SIZE = (180, 135)
WEBCAM_CORNER_ORDER = ["bottom_right", "bottom_left", "top_right", "hidden"]
WEBCAM_POSITIONS = {
    "bottom_right": (WIDTH - WEBCAM_SIZE[0] - 14, HEIGHT - WEBCAM_SIZE[1] - 42),
    "bottom_left": (14, HEIGHT - WEBCAM_SIZE[1] - 42),
    "top_right": (WIDTH - WEBCAM_SIZE[0] - 14, 34),
    "hidden": None,
}

# Bang mau
WHITE = (245, 248, 255)
BLACK = (5, 7, 24)
BLUE = (40, 170, 255)
CYAN = (70, 240, 255)
RED = (255, 65, 75)
ORANGE = (255, 155, 45)
YELLOW = (255, 225, 70)
GREEN = (65, 240, 130)
PURPLE = (180, 90, 255)
PANEL = (17, 25, 57)
MUTED = (145, 160, 195)

# Cau hinh chi tiet tung man choi (Man 1 giu nguyen 40; Man 2 = 50; Man 3 = 50 + Boss)
STAGE_CONFIG = {
    1: {
        "name": "VÀNH ĐAI THIÊN THẠCH",
        "difficulty": "Dễ",
        "target_kills": 40,
        "waves": 4,
        "wave_sizes": [10, 10, 10, 10],
        "wave_size": 10,
        "max_alive": 5,
        "spawn_interval_ms": 900,
        "hp_scale": 1.0,
        "speed_scale": 1.0,
        "damage_scale": 1.0,
        "enemy_pool": [("scout", 75), ("kamikaze", 25)],
        "has_boss": False,
    },
    2: {
        "name": "CĂN CỨ XERON",
        "difficulty": "Trung bình",
        "target_kills": 50,
        "waves": 4,
        "wave_sizes": [12, 12, 13, 13],
        "wave_size": 13,
        "max_alive": 8,
        "spawn_interval_ms": 700,
        "hp_scale": 1.25,
        "speed_scale": 1.15,
        "damage_scale": 1.2,
        "enemy_pool": [
            ("scout", 30),
            ("kamikaze", 20),
            ("shooter", 30),
            ("tank", 20),
        ],
        "has_boss": False,
    },
    3: {
        "name": "TRẬN CHIẾN CUỐI CÙNG",
        "difficulty": "Khó",
        "target_kills": 50,
        "waves": 4,
        "wave_sizes": [12, 12, 13, 13],
        "wave_size": 13,
        "max_alive": 10,
        "spawn_interval_ms": 550,
        "hp_scale": 1.5,
        "speed_scale": 1.3,
        "damage_scale": 1.35,
        "enemy_pool": [
            ("scout", 20),
            ("kamikaze", 20),
            ("shooter", 20),
            ("tank", 20),
            ("elite", 20),
        ],
        "has_boss": True,
    },
}

# Giu tuong thich cac hang so cu tu STAGE_CONFIG
STAGE_TARGETS = {k: v["target_kills"] for k, v in STAGE_CONFIG.items()}
STAGE_NAMES = {k: v["name"] for k, v in STAGE_CONFIG.items()}

WAVE_REST_DURATION_MS = 3000
BOSS_WARNING_DURATION_MS = 3000

# Gioi han vat the toi da de toi uu FPS
MAX_PARTICLES = 60
MAX_ENEMY_BULLETS = 48
MAX_METEORS = 4
MAX_BOSS_MINIONS = 4

# Nut quay ve trang chu tren man hinh Victory
VICTORY_HOME_BUTTON = pygame.Rect(WIDTH // 2 - 150, 455, 300, 54)

# Thong tin cac loai buff khi len cap
BUFF_INFO = {
    1: ("1 - BAN NHANH", "Tang toc do ban laser"),
    2: ("2 - DAN MANH", "Tang sat thuong laser"),
    3: ("3 - TANG MAU", "Them 25 mau toi da"),
    4: ("4 - TEN LUA", "Giam hoi chieu ten lua"),
    5: ("5 - TOC DO", "Tang toc do di chuyen"),
}

# Cac nut bam tren man hinh chinh
HOME_PLAY_BUTTON = pygame.Rect(WIDTH // 2 - 155, 340, 310, 52)
HOME_STAGE_BUTTON = pygame.Rect(WIDTH // 2 - 155, 406, 310, 52)
HOME_INTRO_BUTTON = pygame.Rect(WIDTH // 2 - 155, 472, 310, 52)
HOME_EXIT_BUTTON = pygame.Rect(WIDTH // 2 - 155, 538, 310, 52)

# Cac nut trong man hinh Gioi thieu (3 muc lon + Xem lai cot truyen)
INTRO_HOW_TO_PLAY_BTN = pygame.Rect(WIDTH // 2 - 240, 210, 480, 66)
INTRO_BUFFS_BTN = pygame.Rect(WIDTH // 2 - 240, 294, 480, 66)
INTRO_ENEMIES_BTN = pygame.Rect(WIDTH // 2 - 240, 378, 480, 66)
INTRO_STORY_BTN = pygame.Rect(WIDTH // 2 - 240, 462, 480, 56)

# Nut dieu huong chung cho cac trang Gioi thieu & Boss
INTRO_BACK_BUTTON = pygame.Rect(24, 20, 140, 42)
INTRO_MENU_BUTTON = pygame.Rect(WIDTH - 164, 20, 140, 42)
BOSS_INFO_BUTTON = pygame.Rect(WIDTH // 2 - 240, 622, 480, 48)

# Nut cho man hinh Cot truyen (TIEP TUC & BO QUA)
STORY_CONTINUE_BUTTON = pygame.Rect(WIDTH // 2 - 220, 588, 200, 48)
STORY_SKIP_BUTTON = pygame.Rect(WIDTH // 2 + 20, 588, 200, 48)

STAGE_BUTTONS = {
    1: pygame.Rect(115, 270, 230, 190),
    2: pygame.Rect(385, 270, 230, 190),
    3: pygame.Rect(655, 270, 230, 190),
}
BACK_BUTTON = pygame.Rect(25, 25, 140, 45)

# 3 the buff ngau nhien o giua man hinh khi len cap
LEVEL_UP_CARD_RECTS = {
    1: pygame.Rect(110, 180, 240, 276),
    2: pygame.Rect(380, 180, 240, 276),
    3: pygame.Rect(650, 180, 240, 276),
}
