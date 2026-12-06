import pygame

# Bo cuc 16:9 chuan 3 khu vuc khong chong lan:
# [BEN TRAI: 276px Minimap & Dieu khien] | [O GIUA: 808px Gameplay] | [BEN PHAI: 276px Nhiem vu & Kho do]
WIDTH, HEIGHT = 1360, 760
LEFT_PANEL_W = 276
RIGHT_PANEL_W = 276
PLAY_VIEWPORT = pygame.Rect(LEFT_PANEL_W, 0, WIDTH - LEFT_PANEL_W - RIGHT_PANEL_W, HEIGHT)
LEFT_PANEL_RECT = pygame.Rect(0, 0, LEFT_PANEL_W, HEIGHT)
RIGHT_PANEL_RECT = pygame.Rect(WIDTH - RIGHT_PANEL_W, 0, RIGHT_PANEL_W, HEIGHT)

FPS = 60
WINDOW_TITLE = "ALIEN HUNTER – ABANDONED SPACE STATION"

# ====================================================================
# CAU HINH EASY MODE TAP TRUNG TAI MOT NOI (DE DIEU CHINH SAU NAY)
# ====================================================================
EASY_MODE_CONFIG = {
    "label": "EASY MODE",
    # 1. Kha nang song sot nguoi choi
    "player_max_hp": 150,                 # Tang tu 100 -> 150 HP
    "player_invuln_ms": 850,              # Chong bi ha qua nhanh khi bi danh
    "medkit_heal_hp": 50,                 # Medical Kit hoi 50 HP
    "medic_ally_heal_hp": 35,             # Medical Officer hoi 35 HP/luot
    "medic_ally_max_heals": 4,            # Gioi han 4 luot/man
    "medic_ally_cooldown_ms": 12000,      # Hoi 12s giua cac luot ho tro
    # 2. Giam suc manh quai vat
    "monster_damage_mult": 0.60,          # Giam 40% sat thuong moi loai quai
    "monster_speed_mult": 0.75,           # Giam 25% toc do di chuyen quai
    "monster_attack_cd_mult": 1.45,       # Giam tan suat & tang khoang nghi tan cong (+45%)
    "monster_hp_mult": {
        "alien_grunt": 0.70,              # Giam 30% HP
        "alien_runner": 0.75,             # Giam 25% HP
        "alien_tank": 0.80,               # Giam 20% HP
    },
    "max_active_monsters": {1: 3, 2: 3, 3: 2},  # Giam so quai xuat hien cung luc
    "monster_spawn_rest_ms": 2200,              # Co thoi gian nghi giua cac dot quai
    "monster_min_spawn_dist": 260.0,            # Khong bao gio tao quai ngay sat nguoi choi
    # 3. Tang kha nang tan cong nguoi choi (+30% toc do ban Plasma)
    "fire_delay_ms": 200,                 # Giam tu 260ms -> 200ms (+30% toc do ban)
    "normal_shot_damage": 24.0,
    # 4. Ho tro tim & nhat vat pham + AI Scanner nhanh hon
    "pickup_radius": 132.0,               # Tang pham vi nhat vat pham (tu 92 -> 132px)
    "prompt_radius": 148.0,               # Hien thi thong bao som khi gan vat pham
    "scanner_interval_ms": 160,           # AI Scanner phan hoi nhanh hon
    "scanner_score_threshold": 0.45,      # De nhan dien vat the that hon, van khong cap ao
    "scanner_cooldown_ms": 3500,          # Cooldown chong cong lap hop ly
    # 5. Nhiem vu rut gon tung ban do (EASY MODE)
    "map_objectives": {
        1: {
            "kills": {"alien_grunt": 6},
            "items": {"access_card": 1, "data_module": 1},
            "repairs": [],
            "rescue": ["security_officer"],
        },
        2: {
            "kills": {"alien_runner": 5},
            "items": {"energy_cell": 1, "repair_component": 1},
            "repairs": ["power_grid"],
            "rescue": ["engineer", "medical_officer"],
        },
        3: {
            "kills": {"alien_tank": 3},
            "items": {"communication_device": 1, "navigation_chip": 1},
            "repairs": ["comms_array"],
            "rescue": ["scientist"],
        },
    },
}

# Bien cau hinh toc do di chuyen duy nhat (pixel / giay, chay theo delta time on dinh moi FPS)
PLAYER_MOVE_SPEED = 420.0
PLAYER_MAX_HP = EASY_MODE_CONFIG["player_max_hp"]
NORMAL_SHOT_DAMAGE = EASY_MODE_CONFIG["normal_shot_damage"]
NORMAL_FIRE_DELAY_MS = EASY_MODE_CONFIG["fire_delay_ms"]
MAX_PLAYER_BULLETS = 28
MAX_ENEMY_BULLETS = 24
MAX_PARTICLES = 54
MAX_PARTICLES_LOW_FX = 20

# Khung webcam MediaPipe gon o goc duoi ben phai KHU VUC GAMEPLAY (khong che HUD)
WEBCAM_SIZE = (176, 132)
WEBCAM_CORNER_ORDER = ["play_bottom_right", "play_bottom_left", "hidden"]
WEBCAM_POSITIONS = {
    "play_bottom_right": (PLAY_VIEWPORT.right - WEBCAM_SIZE[0] - 12, PLAY_VIEWPORT.bottom - WEBCAM_SIZE[1] - 28),
    "play_bottom_left": (PLAY_VIEWPORT.left + 12, PLAY_VIEWPORT.bottom - WEBCAM_SIZE[1] - 28),
    "hidden": None,
}

# Bang mau Sci-Fi (Cyan, Xanh duong cong nghe, Den kim loai, Tim neon)
WHITE = (240, 248, 255)
BLACK = (6, 10, 18)
METAL_DARK = (11, 16, 28)
PANEL = (14, 22, 40)
BLUE = (42, 152, 255)
CYAN = (56, 232, 255)
PURPLE = (176, 86, 255)
RED = (255, 64, 88)
ORANGE = (255, 156, 56)
YELLOW = (255, 224, 82)
GREEN = (64, 238, 148)
PINK = (232, 86, 210)
GOLD = (255, 210, 78)
MUTED = (138, 158, 192)

# Nut tren Man hinh chinh (can giua theo WIDTH=1360)
HOME_PLAY_BUTTON = pygame.Rect(WIDTH // 2 - 190, 336, 380, 48)
HOME_STAGE_BUTTON = pygame.Rect(WIDTH // 2 - 190, 394, 380, 48)
HOME_CREW_BUTTON = pygame.Rect(WIDTH // 2 - 190, 452, 380, 48)
HOME_INTRO_BUTTON = pygame.Rect(WIDTH // 2 - 190, 510, 380, 48)
HOME_EXIT_BUTTON = pygame.Rect(WIDTH // 2 - 190, 568, 380, 48)

# Nut am thanh & giam hieu ung goc tren phai
AUDIO_MUTE_BUTTON = pygame.Rect(WIDTH - 228, 16, 134, 32)
AUDIO_VOL_DOWN_BUTTON = pygame.Rect(WIDTH - 88, 16, 32, 32)
AUDIO_VOL_UP_BUTTON = pygame.Rect(WIDTH - 50, 16, 32, 32)
LOW_FX_BUTTON = pygame.Rect(WIDTH - 228, 54, 210, 28)

# Nut chon 3 ban do (MAP 1, MAP 2, MAP 3) can deu tren 1360x760
MAP_BUTTONS = {
    1: pygame.Rect(90, 200, 366, 360),
    2: pygame.Rect(497, 200, 366, 360),
    3: pygame.Rect(904, 200, 366, 360),
}
BACK_BUTTON = pygame.Rect(24, 22, 148, 44)

# Nut trong giao dien Huong dan & Ho so
INTRO_HOW_TO_PLAY_BTN = pygame.Rect(WIDTH // 2 - 280, 206, 560, 72)
INTRO_ITEMS_BTN = pygame.Rect(WIDTH // 2 - 280, 294, 560, 72)
INTRO_ENEMIES_BTN = pygame.Rect(WIDTH // 2 - 280, 382, 560, 72)
INTRO_STORY_BTN = pygame.Rect(WIDTH // 2 - 280, 470, 560, 66)
INTRO_BACK_BUTTON = pygame.Rect(24, 20, 148, 42)
INTRO_MENU_BUTTON = pygame.Rect(WIDTH - 172, 20, 148, 42)

# Nut Cot truyen
STORY_CONTINUE_BUTTON = pygame.Rect(WIDTH // 2 - 230, 636, 210, 50)
STORY_SKIP_BUTTON = pygame.Rect(WIDTH // 2 + 20, 636, 210, 50)

# Nut trong Sidebar Ben Trai (duoi Minimap) & Modal AI Scanner
HUD_SCANNER_BUTTON = pygame.Rect(14, 650, 248, 40)
HUD_MEDKIT_BUTTON = pygame.Rect(14, 700, 248, 40)
SCANNER_CONFIRM_BUTTON = pygame.Rect(WIDTH // 2 - 42, 536, 232, 48)
SCANNER_RETRY_BUTTON = pygame.Rect(WIDTH // 2 + 200, 536, 138, 48)
SCANNER_CLOSE_BUTTON = pygame.Rect(WIDTH // 2 + 348, 536, 114, 48)

# Nut man hinh MISSION COMPLETED, VICTORY & GAME OVER (RETRY / MAIN MENU)
MISSION_CONTINUE_BUTTON = pygame.Rect(WIDTH // 2 - 205, 624, 230, 52)
MISSION_HOME_BUTTON = pygame.Rect(WIDTH // 2 + 45, 624, 165, 52)
VICTORY_HOME_BUTTON = pygame.Rect(WIDTH // 2 - 160, 580, 320, 54)
GAME_OVER_RETRY_BUTTON = pygame.Rect(WIDTH // 2 - 220, 444, 204, 54)
GAME_OVER_MENU_BUTTON = pygame.Rect(WIDTH // 2 + 16, 444, 204, 54)
