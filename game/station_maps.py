"""
Thiet ke lai HOAN TOAN 3 BAN DO TRAM KHONG GIAN thuc te (32x22 o = 1536x1056 px)
voi 3 kien truc hoan toan khac biet, day du tuong, hanh lang, phong rieng, cua thuong,
cua khoa, vat can, toa do quai, vat pham, phi hanh doan va lien thong 100%:

- MAP 1 – RESEARCH LABORATORY (Kien truc canh khoa hoc nhieu phong nho & hanh lang ngang)
- MAP 2 – POWER CONTROL       (Kien truc Lo Phan Ung trung tam lon & vong duong ong cong nghiep)
- MAP 3 – COMMAND CENTER      (Kien truc Dai sanh Chi Huy phia bac + Nha Chua Tau khong lo ben trai)
"""

import pygame

from game.config import EASY_MODE_CONFIG

TILE_SIZE = 48
MAP_COLS = 32
MAP_ROWS = 22
WORLD_W = MAP_COLS * TILE_SIZE  # 1536
WORLD_H = MAP_ROWS * TILE_SIZE  # 1056


def _empty_grid():
    return [["#" for _ in range(MAP_COLS)] for _ in range(MAP_ROWS)]


def _carve_rect(grid, c0, r0, c1, r1, ch="."):
    for r in range(max(1, r0), min(MAP_ROWS - 1, r1 + 1)):
        for c in range(max(1, c0), min(MAP_COLS - 1, c1 + 1)):
            grid[r][c] = ch


def _tile_center(col, row):
    return (col * TILE_SIZE + TILE_SIZE // 2, row * TILE_SIZE + TILE_SIZE // 2)


def _tile_rect(col, row):
    return pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)


# ====================================================================
# MAP 1 – RESEARCH LABORATORY
# Bo cuc nhieu phong nho ket noi bang hanh lang:
# Khu Xuat Phat (Tay) -> Khu Nghien Cuu (Trung tam) -> Phong Thi Nghiem (Tay Bac),
# Khu Y Te (Tay Nam), Phong Du Lieu (Dong Bac), Phong An Ninh (Giua Dong),
# Khu Giam Giu (Dong Nam - nhieu phong nho), Khu Giai Cuu Security Officer (Cuc Dong, khoa).
# ====================================================================
def _build_map_1_data():
    g = _empty_grid()

    _carve_rect(g, 2, 9, 5, 13)     # Khu Xuat Phat (Cua khoi hanh phia Tay)
    _carve_rect(g, 8, 7, 14, 14)    # Khu Nghien Cuu (Sanh khoa hoc)
    _carve_rect(g, 3, 2, 10, 5)     # Phong Thi Nghiem (Tay Bac)
    _carve_rect(g, 3, 16, 10, 19)   # Khu Y Te (Tay Nam)
    _carve_rect(g, 17, 2, 24, 5)    # Phong Du Lieu (Dong Bac)
    _carve_rect(g, 17, 8, 22, 13)   # Phong An Ninh (Giua Dong)
    # Khu Giam Giu (Dong Nam - 2 phong nho thong nhau bang hanh lang giam)
    _carve_rect(g, 16, 16, 19, 19)
    _carve_rect(g, 21, 16, 24, 19)
    _carve_rect(g, 20, 17, 20, 18)
    _carve_rect(g, 26, 7, 30, 14)   # Khu Giai Cuu Security Officer (Cuc Dong - bi khoa)

    # Hanh lang ket noi cac phong
    _carve_rect(g, 6, 10, 7, 12)    # Xuat phat -> Khu Nghien Cuu
    _carve_rect(g, 8, 6, 9, 6)      # Khu Nghien Cuu -> Phong Thi Nghiem (Cua thuong)
    _carve_rect(g, 8, 15, 9, 15)    # Khu Nghien Cuu -> Khu Y Te (Cua thuong)
    _carve_rect(g, 15, 9, 16, 11)   # Khu Nghien Cuu -> Phong An Ninh
    _carve_rect(g, 19, 6, 20, 7)    # Phong An Ninh -> Phong Du Lieu (Cua thuong)
    _carve_rect(g, 18, 14, 19, 15)  # Phong An Ninh -> Khu Giam Giu
    _carve_rect(g, 23, 10, 25, 11)  # Phong An Ninh -> Khu Giai Cuu (Cua An Ninh khoa!)

    # Vat can / Ban thi nghiem & thung thiet bi
    for c, r in [(10, 9), (12, 12), (6, 3), (6, 18), (20, 3), (19, 10), (22, 18)]:
        g[r][c] = "O"

    doors = [
        {
            "id": "m1_lab_door",
            "name": "Cửa Phòng Thí Nghiệm",
            "tiles": [(8, 6), (9, 6)],
            "locked": False,
            "requires_item": None,
            "requires_repair": False,
        },
        {
            "id": "m1_med_door",
            "name": "Cửa Khu Y Tế",
            "tiles": [(8, 15), (9, 15)],
            "locked": False,
            "requires_item": None,
            "requires_repair": False,
        },
        {
            "id": "m1_data_door",
            "name": "Cửa Phòng Dữ Liệu",
            "tiles": [(19, 6), (20, 6)],
            "locked": False,
            "requires_item": None,
            "requires_repair": False,
        },
        {
            "id": "lab_security_door",
            "name": "Cửa An Ninh — Khu Giải Cứu",
            "tiles": [(24, 10), (24, 11)],
            "locked": True,
            "requires_item": ("access_card", 1),
            "requires_repair": False,
        },
    ]

    rooms = [
        {"name": "KHU XUẤT PHÁT", "center": _tile_center(3, 10), "color": (64, 238, 148)},
        {"name": "KHU NGHIÊN CỨU", "center": _tile_center(11, 8), "color": (56, 232, 255)},
        {"name": "PHÒNG THÍ NGHIỆM", "center": _tile_center(6, 2), "color": (56, 232, 255)},
        {"name": "KHU Y TẾ", "center": _tile_center(6, 16), "color": (82, 245, 168)},
        {"name": "PHÒNG DỮ LIỆU", "center": _tile_center(20, 2), "color": (176, 86, 255)},
        {"name": "PHÒNG AN NINH", "center": _tile_center(19, 8), "color": (255, 156, 56)},
        {"name": "KHU GIAM GIỮ", "center": _tile_center(20, 16), "color": (255, 120, 120)},
        {"name": "KHU GIẢI CỨU", "center": _tile_center(28, 8), "color": (255, 210, 78)},
    ]

    # 6 Alien Grunt (EASY MODE — dat xa diem xuat phat nguoi choi)
    spawns_monsters = [
        ("alien_grunt", _tile_center(12, 11)),
        ("alien_grunt", _tile_center(13, 8)),
        ("alien_grunt", _tile_center(8, 4)),
        ("alien_grunt", _tile_center(9, 18)),
        ("alien_grunt", _tile_center(20, 4)),
        ("alien_grunt", _tile_center(21, 11)),
    ]

    map_items = [
        {"id": "m1_card", "item_id": "access_card", "pos": _tile_center(21, 9), "room": "Phòng An Ninh"},
        {"id": "m1_data1", "item_id": "data_module", "pos": _tile_center(23, 3), "room": "Phòng Dữ Liệu"},
        {"id": "m1_med", "item_id": "medical_kit", "pos": _tile_center(4, 18), "room": "Khu Y Tế"},
    ]

    crew_pods = [
        {
            "crew_id": "security_officer",
            "pos": _tile_center(28, 11),
            "room": "Khu Giải Cứu",
            "requires_door_open": "lab_security_door",
            "requires_repair": False,
        }
    ]

    return {
        "id": 1,
        "code": "MAP 1",
        "name": "RESEARCH LABORATORY",
        "vn_name": "KHU NGHIÊN CỨU BỎ HOANG",
        "theme": "lab",
        "bgm_key": "stage1",
        "grid": g,
        "spawn": _tile_center(3, 11),
        "rooms": rooms,
        "doors": doors,
        "monsters": spawns_monsters,
        "items": map_items,
        "terminals": [],
        "crew_pods": crew_pods,
        "objectives": EASY_MODE_CONFIG["map_objectives"][1],
        "briefing": "EASY MODE: Diệt 6 Alien Grunt, thu thập 1 Access Card + 1 Data Module, mở Cửa An Ninh và giải cứu Security Officer.",
    }


# ====================================================================
# MAP 2 – POWER CONTROL
# Kien truc cong nghiep huong tam:
# Lo Phan Ung Trung Tam rong lon o chinh giua, bao quanh boi vong Duong Ong Nang Luong,
# noi ra Phong May Phat Dien (Tay), Phong Ky Thuat (Tay Bac - Medical Officer),
# Phong Sua Chua (Dong Bac), Kho Linh Kien (Dong Nam) va Khu Cuu Ho (Cuc Dong - khoa dien).
# ====================================================================
def _build_map_2_data():
    g = _empty_grid()

    _carve_rect(g, 13, 18, 18, 20)  # Khu Xuat Phat (phia Nam)
    _carve_rect(g, 11, 7, 20, 14)   # Lo Phan Ung Trung Tam (buong bat giac rong)
    # Vong Duong Ong Nang Luong bao quanh phia Bac, Tay va Nam Lo Phan Ung
    _carve_rect(g, 9, 4, 22, 5)     # Duong ong Bac
    _carve_rect(g, 8, 5, 9, 16)     # Duong ong Tay
    _carve_rect(g, 9, 16, 21, 16)   # Duong ong Nam
    _carve_rect(g, 22, 5, 22, 16)   # Duong ong Dong (tru doan cua khoa)

    _carve_rect(g, 2, 8, 6, 14)     # Phong May Phat Dien (Cuc Tay)
    _carve_rect(g, 2, 2, 7, 5)      # Phong Ky Thuat (Tay Bac - Medical Officer)
    _carve_rect(g, 24, 2, 30, 5)    # Phong Sua Chua (Dong Bac)
    _carve_rect(g, 24, 16, 30, 19)  # Kho Linh Kien (Dong Nam)
    _carve_rect(g, 25, 8, 30, 13)   # Khu Cuu Ho Engineer (Cuc Dong - bi khoa dien)

    # Hanh lang & cua ket noi vong duong ong voi cac phong
    _carve_rect(g, 15, 15, 16, 17)  # Xuat phat -> Duong ong Nam -> Lo Phan Ung
    _carve_rect(g, 15, 6, 16, 6)    # Lo Phan Ung -> Duong ong Bac
    _carve_rect(g, 10, 10, 10, 11)  # Lo Phan Ung -> Duong ong Tay
    _carve_rect(g, 7, 10, 7, 11)    # Duong ong Tay -> Phong May Phat Dien (Cua thuong)
    _carve_rect(g, 8, 3, 8, 4)      # Duong ong Tay Bac -> Phong Ky Thuat
    _carve_rect(g, 23, 4, 23, 5)    # Duong ong Bac -> Phong Sua Chua (Cua thuong)
    _carve_rect(g, 23, 16, 23, 17)  # Duong ong Dong -> Kho Linh Kien (Cua thuong)
    _carve_rect(g, 21, 10, 24, 11)  # Lo Phan Ung -> Duong ong Dong -> Khu Cuu Ho (Cua khoa dien!)

    # Tru Loi Lo Phan Ung o chinh giua + may phat + ke linh kien
    for c, r in [(14, 10), (17, 10), (14, 12), (17, 12), (4, 11), (27, 3), (27, 18)]:
        g[r][c] = "O"

    doors = [
        {
            "id": "m2_gen_door",
            "name": "Cửa Phòng Máy Phát Điện",
            "tiles": [(7, 10), (7, 11)],
            "locked": False,
            "requires_item": None,
            "requires_repair": False,
        },
        {
            "id": "m2_workshop_door",
            "name": "Cửa Phòng Sửa Chữa",
            "tiles": [(23, 4), (23, 5)],
            "locked": False,
            "requires_item": None,
            "requires_repair": False,
        },
        {
            "id": "power_rescue_door",
            "name": "Cửa Khu Cứu Hộ (Cần Khôi Phục Điện)",
            "tiles": [(24, 10), (24, 11)],
            "locked": True,
            "requires_item": None,
            "requires_repair": "power_grid",
        },
    ]

    rooms = [
        {"name": "KHU XUẤT PHÁT", "center": _tile_center(15, 19), "color": (64, 238, 148)},
        {"name": "LÒ PHẢN ỨNG TRUNG TÂM", "center": _tile_center(15, 8), "color": (255, 156, 56)},
        {"name": "ĐƯỜNG ỐNG NĂNG LƯỢNG", "center": _tile_center(15, 4), "color": (56, 232, 255)},
        {"name": "PHÒNG MÁY PHÁT ĐIỆN", "center": _tile_center(4, 8), "color": (56, 232, 255)},
        {"name": "PHÒNG KỸ THUẬT", "center": _tile_center(4, 2), "color": (176, 86, 255)},
        {"name": "PHÒNG SỬA CHỮA", "center": _tile_center(27, 2), "color": (255, 224, 82)},
        {"name": "KHO LINH KIỆN", "center": _tile_center(27, 16), "color": (255, 156, 56)},
        {"name": "KHU CỨU HỘ", "center": _tile_center(27, 8), "color": (255, 210, 78)},
    ]

    # 5 Alien Runner (EASY MODE — dat xa diem xuat phat)
    spawns_monsters = [
        ("alien_runner", _tile_center(12, 9)),
        ("alien_runner", _tile_center(19, 10)),
        ("alien_runner", _tile_center(4, 10)),
        ("alien_runner", _tile_center(6, 4)),
        ("alien_runner", _tile_center(26, 4)),
    ]

    map_items = [
        {"id": "m2_cell1", "item_id": "energy_cell", "pos": _tile_center(3, 13), "room": "Phòng Máy Phát Điện"},
        {"id": "m2_rep1", "item_id": "repair_component", "pos": _tile_center(29, 17), "room": "Kho Linh Kiện"},
        {"id": "m2_med", "item_id": "medical_kit", "pos": _tile_center(12, 13), "room": "Lò Phản Ứng Trung Tâm"},
    ]

    terminals = [
        {
            "id": "power_grid",
            "name": "TRẠM KHÔI PHỤC HỆ THỐNG ĐIỆN",
            "pos": _tile_center(15, 11),
            "room": "Lò Phản Ứng Trung Tâm",
            "requires_items": {"energy_cell": 1, "repair_component": 1},
            "duration_ms": 1800,
            "completed": False,
            "progress_ms": 0,
            "unlocks_door": "power_rescue_door",
        }
    ]

    crew_pods = [
        {
            "crew_id": "medical_officer",
            "pos": _tile_center(3, 3),
            "room": "Phòng Kỹ Thuật",
            "requires_door_open": None,
            "requires_repair": False,
        },
        {
            "crew_id": "engineer",
            "pos": _tile_center(28, 10),
            "room": "Khu Cứu Hộ",
            "requires_door_open": "power_rescue_door",
            "requires_repair": True,
        },
    ]

    return {
        "id": 2,
        "code": "MAP 2",
        "name": "POWER CONTROL",
        "vn_name": "KHU NĂNG LƯỢNG",
        "theme": "power",
        "bgm_key": "stage2",
        "grid": g,
        "spawn": _tile_center(15, 19),
        "rooms": rooms,
        "doors": doors,
        "monsters": spawns_monsters,
        "items": map_items,
        "terminals": terminals,
        "crew_pods": crew_pods,
        "objectives": EASY_MODE_CONFIG["map_objectives"][2],
        "briefing": "EASY MODE: Diệt 5 Alien Runner, thu thập 1 Energy Cell + 1 Repair Component, khôi phục điện và giải cứu Engineer + Medical Officer.",
    }


# ====================================================================
# MAP 3 – COMMAND CENTER
# Kien truc Dai Sanh & Nha Chua Tau:
# Nha Chua Tau khong lo doc toan bo canh Tay, Phong Chi Huy rong lon phia Bac,
# Phong Dieu Khien o truc trung tam, Trung Tam Lien Lac (Dong Nam),
# Phong Du Lieu Toi Mat (Dong Bac), Khu Giai Cuu Cuoi Cung (Cuc Dong - khoa lien lac).
# ====================================================================
def _build_map_3_data():
    g = _empty_grid()

    _carve_rect(g, 14, 17, 19, 20)  # Khu Xuat Phat (Cua vao Nam)
    _carve_rect(g, 2, 3, 10, 18)    # Nha Chua Tau (sanh tau con thoi khong lo ben Tay)
    _carve_rect(g, 13, 2, 24, 6)    # Phong Chi Huy (Dai sanh chi huy rong phia Bac)
    _carve_rect(g, 13, 9, 21, 14)   # Phong Dieu Khien (Truc trung tam)
    _carve_rect(g, 22, 15, 29, 19)  # Trung Tam Lien Lac (Dong Nam)
    _carve_rect(g, 26, 2, 30, 6)    # Phong Du Lieu Toi Mat (Dong Bac)
    _carve_rect(g, 25, 8, 30, 13)   # Khu Giai Cuu Cuoi Cung (Cuc Dong - bi khoa)

    # Cac dai hanh lang lon ket noi
    _carve_rect(g, 11, 4, 12, 5)    # Nha Chua Tau -> Phong Chi Huy (Cua thuong)
    _carve_rect(g, 11, 11, 12, 12)  # Nha Chua Tau -> Phong Dieu Khien (Hanh lang lon)
    _carve_rect(g, 16, 7, 18, 8)    # Phong Chi Huy -> Phong Dieu Khien (Dai hanh lang bac-nam)
    _carve_rect(g, 16, 15, 17, 16)  # Xuat phat -> Phong Dieu Khien
    _carve_rect(g, 20, 17, 21, 18)  # Xuat phat -> Trung Tam Lien Lac
    _carve_rect(g, 25, 4, 25, 5)    # Phong Chi Huy -> Phong Du Lieu Toi Mat (Cua thuong)
    _carve_rect(g, 22, 10, 24, 11)  # Phong Dieu Khien -> Khu Giai Cuu Cuoi Cung (Cua khoa lien lac!)

    # Tau con thoi trong Nha Chua Tau + ban holo Phong Chi Huy + tram du lieu
    for c, r in [(5, 8), (6, 8), (5, 9), (6, 9), (5, 10), (6, 10), (18, 4), (19, 4), (17, 11), (28, 4)]:
        g[r][c] = "O"

    doors = [
        {
            "id": "m3_hangar_door",
            "name": "Cửa Nhà Chứa Tàu",
            "tiles": [(11, 4), (11, 5)],
            "locked": False,
            "requires_item": None,
            "requires_repair": False,
        },
        {
            "id": "m3_secret_door",
            "name": "Cửa Phòng Dữ Liệu Tối Mật",
            "tiles": [(25, 4), (25, 5)],
            "locked": False,
            "requires_item": None,
            "requires_repair": False,
        },
        {
            "id": "cmd_final_door",
            "name": "Cửa Khu Giải Cứu Cuối Cùng (Cần Khôi Phục Liên Lạc)",
            "tiles": [(24, 10), (24, 11)],
            "locked": True,
            "requires_item": None,
            "requires_repair": "comms_array",
        },
    ]

    rooms = [
        {"name": "KHU XUẤT PHÁT", "center": _tile_center(16, 19), "color": (64, 238, 148)},
        {"name": "NHÀ CHỨA TÀU", "center": _tile_center(6, 4), "color": (56, 232, 255)},
        {"name": "PHÒNG CHỈ HUY", "center": _tile_center(18, 2), "color": (56, 232, 255)},
        {"name": "PHÒNG ĐIỀU KHIỂN", "center": _tile_center(17, 9), "color": (176, 86, 255)},
        {"name": "TRUNG TÂM LIÊN LẠC", "center": _tile_center(25, 15), "color": (255, 224, 82)},
        {"name": "PHÒNG DỮ LIỆU TỐI MẬT", "center": _tile_center(28, 2), "color": (176, 86, 255)},
        {"name": "KHU GIẢI CỨU CUỐI", "center": _tile_center(27, 8), "color": (255, 210, 78)},
    ]

    # 3 Alien Tank (EASY MODE — dat xa diem xuat phat)
    spawns_monsters = [
        ("alien_tank", _tile_center(4, 14)),
        ("alien_tank", _tile_center(15, 5)),
        ("alien_tank", _tile_center(27, 17)),
    ]

    map_items = [
        {"id": "m3_comm", "item_id": "communication_device", "pos": _tile_center(22, 3), "room": "Phòng Chỉ Huy"},
        {"id": "m3_nav", "item_id": "navigation_chip", "pos": _tile_center(3, 5), "room": "Nhà Chứa Tàu"},
        {"id": "m3_med", "item_id": "medical_kit", "pos": _tile_center(29, 3), "room": "Phòng Dữ Liệu Tối Mật"},
    ]

    terminals = [
        {
            "id": "comms_array",
            "name": "TRẠM KHÔI PHỤC HỆ THỐNG LIÊN LẠC",
            "pos": _tile_center(25, 17),
            "room": "Trung Tâm Liên Lạc",
            "requires_items": {"communication_device": 1, "navigation_chip": 1},
            "duration_ms": 2000,
            "completed": False,
            "progress_ms": 0,
            "unlocks_door": "cmd_final_door",
        }
    ]

    crew_pods = [
        {
            "crew_id": "scientist",
            "pos": _tile_center(28, 10),
            "room": "Khu Giải Cứu Cuối",
            "requires_door_open": "cmd_final_door",
            "requires_repair": True,
        }
    ]

    return {
        "id": 3,
        "code": "MAP 3",
        "name": "COMMAND CENTER",
        "vn_name": "TRUNG TÂM ĐIỀU KHIỂN",
        "theme": "cmd",
        "bgm_key": "stage3",
        "grid": g,
        "spawn": _tile_center(16, 19),
        "rooms": rooms,
        "doors": doors,
        "monsters": spawns_monsters,
        "items": map_items,
        "terminals": terminals,
        "crew_pods": crew_pods,
        "objectives": EASY_MODE_CONFIG["map_objectives"][3],
        "briefing": "EASY MODE: Diệt 3 Alien Tank, thu thập 1 Communication Device + 1 Navigation Chip, khôi phục liên lạc và giải cứu Scientist.",
    }


MAP_BUILDERS = {
    1: _build_map_1_data,
    2: _build_map_2_data,
    3: _build_map_3_data,
}

MAP_META = {
    1: {
        "name": "RESEARCH LABORATORY",
        "vn_name": "KHU NGHIÊN CỨU BỎ HOANG",
        "summary": "6 Alien Grunt • 1 Access Card • 1 Data Module • Giải cứu Security Officer",
        "accent": (56, 232, 255),
    },
    2: {
        "name": "POWER CONTROL",
        "vn_name": "KHU NĂNG LƯỢNG",
        "summary": "5 Alien Runner • 1 Energy Cell • 1 Repair Component • Khôi phục điện • Engineer & Medical",
        "accent": (255, 156, 56),
    },
    3: {
        "name": "COMMAND CENTER",
        "vn_name": "TRUNG TÂM ĐIỀU KHIỂN",
        "summary": "3 Alien Tank • 1 Comm Device • 1 Nav Chip • Khôi phục liên lạc • Giải cứu Scientist",
        "accent": (176, 86, 255),
    },
}


class StationMap:
    """Ban do tram khong gian thuc te co va cham tuong/vat can/cua khoa & kiem tra duong nhin."""

    def __init__(self, map_id):
        data = MAP_BUILDERS[int(map_id)]()
        self.id = data["id"]
        self.code = data["code"]
        self.name = data["name"]
        self.vn_name = data["vn_name"]
        self.theme = data["theme"]
        self.bgm_key = data["bgm_key"]
        self.grid = data["grid"]
        self.spawn = data["spawn"]
        self.rooms = data["rooms"]
        self.doors = [dict(d, tiles=list(d["tiles"])) for d in data["doors"]]
        self.initial_monsters = list(data["monsters"])
        self.initial_items = [dict(it) for it in data["items"]]
        self.terminals = [dict(t, requires_items=dict(t["requires_items"])) for t in data["terminals"]]
        self.crew_pods = [dict(cp) for cp in data["crew_pods"]]
        self.objectives = data["objectives"]
        self.briefing = data["briefing"]

        self.wall_rects = []
        self.obstacle_rects = []
        self._build_static_colliders()

    def _build_static_colliders(self):
        self.wall_rects.clear()
        self.obstacle_rects.clear()
        for r in range(MAP_ROWS):
            for c in range(MAP_COLS):
                ch = self.grid[r][c]
                if ch == "#":
                    self.wall_rects.append(_tile_rect(c, r))
                elif ch == "O":
                    self.obstacle_rects.append(_tile_rect(c, r).inflate(-8, -8))

    def get_locked_door_rects(self):
        rects = []
        for door in self.doors:
            if door["locked"]:
                for c, r in door["tiles"]:
                    rects.append(_tile_rect(c, r))
        return rects

    def get_all_solid_rects(self):
        return self.wall_rects + self.obstacle_rects + self.get_locked_door_rects()

    def get_door_by_id(self, door_id):
        for door in self.doors:
            if door["id"] == door_id:
                return door
        return None

    def get_door_center(self, door):
        if not door["tiles"]:
            return self.spawn
        xs = [c * TILE_SIZE + TILE_SIZE // 2 for c, _ in door["tiles"]]
        ys = [r * TILE_SIZE + TILE_SIZE // 2 for _, r in door["tiles"]]
        return (int(sum(xs) / len(xs)), int(sum(ys) / len(ys)))

    def move_rect_with_collision(self, rect, dx, dy):
        solids = self.get_all_solid_rects()
        if dx != 0:
            rect.x += int(round(dx))
            rect.x = max(TILE_SIZE, min(WORLD_W - TILE_SIZE - rect.width, rect.x))
            for wall in solids:
                if rect.colliderect(wall):
                    if dx > 0:
                        rect.right = wall.left
                    else:
                        rect.left = wall.right
        if dy != 0:
            rect.y += int(round(dy))
            rect.y = max(TILE_SIZE, min(WORLD_H - TILE_SIZE - rect.height, rect.y))
            for wall in solids:
                if rect.colliderect(wall):
                    if dy > 0:
                        rect.bottom = wall.top
                    else:
                        rect.top = wall.bottom

    def point_hits_wall(self, x, y):
        pt = pygame.Rect(int(x) - 3, int(y) - 3, 6, 6)
        for wall in self.get_all_solid_rects():
            if wall.colliderect(pt):
                return True
        return False

    def has_line_of_sight(self, p1, p2):
        solids = self.get_all_solid_rects()
        for wall in solids:
            if wall.clipline(p1, p2):
                return False
        return True
