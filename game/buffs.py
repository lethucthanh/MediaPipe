import random

from game.config import BLUE, CYAN, GREEN, ORANGE, PURPLE, RED, YELLOW


# Danh sach day du 10 buff theo thiet ke game CHIEN BINH KHONG GIAN
BUFF_DEFINITIONS = {
    "shield": {
        "id": "shield",
        "name": "KHIÊN BẢO VỆ",
        "icon": "buff_shield",
        "color": CYAN,
        "desc": "Giảm 100% sát thương",
        "stat_first": "Miễn nhiễm sát thương",
        "stat_stack": "Gia hạn thêm +5 giây",
        "duration_ms": 10000,
        "duration_text": "Hiệu lực: 10 giây",
        "scope": "timed",
        "max_duration_ms": 20000,
    },
    "max_health": {
        "id": "max_health",
        "name": "TĂNG MÁU TỐI ĐA",
        "icon": "buff_health",
        "color": RED,
        "desc": "Tăng HP tối đa và hồi máu",
        "stat_first": "+25 HP tối đa & +25 HP",
        "stat_stack": "+25 HP tối đa & +25 HP",
        "duration_ms": None,
        "duration_text": "Vĩnh viễn (tối đa 300 HP)",
        "scope": "permanent",
        "max_hp_cap": 300,
    },
    "triple_shot": {
        "id": "triple_shot",
        "name": "BẮN BA",
        "icon": "buff_triple_shot",
        "color": ORANGE,
        "desc": "Bắn 3 luồng đạn cùng lúc",
        "stat_first": "3 luồng laser song song",
        "stat_stack": "+25% sát thương đạn (tối đa +100%)",
        "duration_ms": None,
        "duration_text": "Hiệu lực: Hết màn",
        "scope": "stage",
        "first_bonus": 0.0,
        "extra_bonus": 0.25,
        "max_bonus": 1.00,
    },
    "speed": {
        "id": "speed",
        "name": "TĂNG TỐC",
        "icon": "buff_speed",
        "color": BLUE,
        "desc": "Tăng tốc độ di chuyển",
        "stat_first": "+50% tốc độ di chuyển",
        "stat_stack": "+25% bổ sung (tối đa +100%)",
        "duration_ms": 15000,
        "duration_text": "Hiệu lực: 15 giây",
        "scope": "timed",
        "first_bonus": 0.50,
        "extra_bonus": 0.25,
        "max_bonus": 1.00,
    },
    "heal": {
        "id": "heal",
        "name": "HỒI MÁU",
        "icon": "buff_heal_plus",
        "color": GREEN,
        "desc": "Hồi phục máu ngay lập tức",
        "stat_first": "Hồi ngay +30 HP",
        "stat_stack": "Hồi ngay +30 HP",
        "duration_ms": None,
        "duration_text": "Tác dụng tức thì",
        "scope": "instant",
    },
    "damage": {
        "id": "damage",
        "name": "TĂNG SÁT THƯƠNG",
        "icon": "buff_damage_diamond",
        "color": PURPLE,
        "desc": "Tăng sát thương đạn laser",
        "stat_first": "+50% sát thương",
        "stat_stack": "+25% bổ sung (tối đa +150%)",
        "duration_ms": 15000,
        "duration_text": "Hiệu lực: 15 giây",
        "scope": "timed",
        "first_bonus": 0.50,
        "extra_bonus": 0.25,
        "max_bonus": 1.50,
    },
    "missile_power": {
        "id": "missile_power",
        "name": "TÊN LỬA MẠNH",
        "icon": "buff_rocket_icon",
        "color": CYAN,
        "desc": "Tăng sức mạnh tên lửa",
        "stat_first": "+50% sát thương tên lửa",
        "stat_stack": "+25% bổ sung (tối đa +150%)",
        "duration_ms": None,
        "duration_text": "Hiệu lực: Hết màn",
        "scope": "stage",
        "first_bonus": 0.50,
        "extra_bonus": 0.25,
        "max_bonus": 1.50,
    },
    "rapid_fire": {
        "id": "rapid_fire",
        "name": "TĂNG TỐC ĐỘ BẮN",
        "icon": "buff_clock",
        "color": BLUE,
        "desc": "Giảm thời gian chờ khi bắn",
        "stat_first": "-50% thời gian chờ bắn",
        "stat_stack": "-25% bổ sung (tối đa -70%)",
        "duration_ms": 15000,
        "duration_text": "Hiệu lực: 15 giây",
        "scope": "timed",
        "first_bonus": 0.50,
        "extra_bonus": 0.25,
        "max_bonus": 0.70,
    },
    "lucky_gold": {
        "id": "lucky_gold",
        "name": "VÀNG MAY MẮN",
        "icon": "buff_gold_coin",
        "color": YELLOW,
        "desc": "Tăng phần thưởng khi diệt quái",
        "stat_first": "+50% điểm thưởng",
        "stat_stack": "+25% bổ sung (tối đa +150%)",
        "duration_ms": None,
        "duration_text": "Hiệu lực: Hết màn",
        "scope": "stage",
        "first_bonus": 0.50,
        "extra_bonus": 0.25,
        "max_bonus": 1.50,
    },
    "exp_boost": {
        "id": "exp_boost",
        "name": "TĂNG KINH NGHIỆM",
        "icon": "buff_exp_star",
        "color": PURPLE,
        "desc": "Tăng EXP nhận từ quái & Boss",
        "stat_first": "+50% EXP nhận được",
        "stat_stack": "+25% bổ sung (tối đa +150%)",
        "duration_ms": 15000,
        "duration_text": "Hiệu lực: 15 giây",
        "scope": "timed",
        "first_bonus": 0.50,
        "extra_bonus": 0.25,
        "max_bonus": 1.50,
    },
    "cooldown_reduction": {
        "id": "cooldown_reduction",
        "name": "GIẢM HỒI CHIÊU",
        "icon": "buff_clock",
        "color": CYAN,
        "desc": "Giảm thời gian hồi mọi kỹ năng",
        "stat_first": "-25% hồi chiêu kỹ năng",
        "stat_stack": "-10% bổ sung (tối đa -50%)",
        "duration_ms": None,
        "duration_text": "Hiệu lực: Hết màn",
        "scope": "stage",
        "first_bonus": 0.25,
        "extra_bonus": 0.10,
        "max_bonus": 0.50,
    },
    "shield_upgrade": {
        "id": "shield_upgrade",
        "name": "KHIÊN NÂNG CẤP",
        "icon": "buff_shield",
        "color": BLUE,
        "desc": "Tăng thời gian & độ bền khiên",
        "stat_first": "+2 giây thời gian khiên",
        "stat_stack": "+1 giây bổ sung (tối đa +4s)",
        "duration_ms": None,
        "duration_text": "Hiệu lực: Hết màn",
        "scope": "stage",
        "first_bonus": 2.0,
        "extra_bonus": 1.0,
        "max_bonus": 4.0,
    },
    "double_missile": {
        "id": "double_missile",
        "name": "TÊN LỬA ĐÔI",
        "icon": "buff_rocket_icon",
        "color": ORANGE,
        "desc": "Phóng 2 tên lửa truy đuổi cùng lúc",
        "stat_first": "Bắn 2 tên lửa truy đuổi",
        "stat_stack": "+25% sát thương tên lửa",
        "duration_ms": None,
        "duration_text": "Hiệu lực: Hết màn",
        "scope": "stage",
        "first_bonus": 0.0,
        "extra_bonus": 0.25,
        "max_bonus": 1.00,
    },
}

ALL_BUFF_IDS = list(BUFF_DEFINITIONS.keys())
MAX_BUFF_DROPS_ON_SCREEN = 3
BUFF_DROP_CHANCE = 0.20


def compute_stack_bonus(buff_id, stacks):
    """
    Tinh he so cong don co gioi han toi da:
    - Lan 1: +50% (first_bonus)
    - Lan 2+: moi lan +25% bo sung (extra_bonus)
    - Gioi han toi da: max_bonus
    """
    if stacks <= 0:
        return 0.0
    spec = BUFF_DEFINITIONS.get(buff_id, {})
    first_b = spec.get("first_bonus", 0.50)
    extra_b = spec.get("extra_bonus", 0.25)
    max_b = spec.get("max_bonus", 1.50)
    return min(max_b, first_b + (stacks - 1) * extra_b)


def pick_random_level_up_choices(count=3):
    """Chon ngau nhien 3 buff khac nhau de hien thi khi len cap."""
    n = min(count, len(ALL_BUFF_IDS))
    return random.sample(ALL_BUFF_IDS, n)


def get_buff_stat_preview(buff_id, current_stacks):
    """Tra ve chuoi chi so tang them cho the buff tuy theo so lan da cong don."""
    spec = BUFF_DEFINITIONS[buff_id]
    if current_stacks <= 0:
        return spec["stat_first"]
    return f"{spec['stat_stack']} (Đang x{current_stacks})"
