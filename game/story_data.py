"""
Du lieu Cot truyen va thong tin Gioi thieu cho game CHIEN BINH KHONG GIAN.
Moi thong so ky nang, buff, quai va Boss deu lay chinh xac tu code hien tai.
"""

from game.config import BLUE, CYAN, GREEN, ORANGE, PURPLE, RED, STAGE_CONFIG, YELLOW


STORY_TITLE = "CHIẾN BINH KHÔNG GIAN - CUỘC CHIẾN CUỐI CÙNG"

# Cac chuong cot truyen: moi chuong gom danh sach doan hoi thoai (speaker, portrait_sprite, text)
STORY_CHAPTERS = {
    "prologue": {
        "title": STORY_TITLE,
        "subtitle": "PHẦN MỞ ĐẦU • NĂM 2289",
        "slides": [
            (
                "TỔNG CHỈ HUY THIÊN HÀ",
                "player_ship",
                "Năm 2289, Đế chế Hắc Ám bất ngờ xuất hiện từ vùng không gian sâu và bắt đầu xâm lược các hành tinh.",
            ),
            (
                "TỔNG CHỈ HUY THIÊN HÀ",
                "dark_emperor",
                "Chúng đã đánh cắp Lõi Thiên Hà — nguồn năng lượng tối thượng bảo vệ toàn bộ nền văn minh loài người.",
            ),
            (
                "PHI CÔNG KAI",
                "player_ship",
                "Tôi là Kai, phi công chiến đấu của phi thuyền Star Fighter. Tôi nhận nhiệm vụ tiêu diệt quân địch và thu hồi Lõi Thiên Hà!",
            ),
        ],
    },
    "stage_1_intro": {
        "title": "MÀN 1 - VÀNH ĐAI THIÊN THẠCH",
        "subtitle": f"NHIỆM VỤ: TIÊU DIỆT {STAGE_CONFIG[1]['target_kills']} QUÁI (4 WAVE)",
        "slides": [
            (
                "TÍN HIỆU CẦU CỨU",
                "player_ship",
                "Khẩn cấp! Căn cứ không gian ngoài Vành Đai Thiên Thạch đang bị Đế chế Hắc Ám bao vây!",
            ),
            (
                "PHI CÔNG KAI",
                "scout",
                "Trên đường tiếp cận, đội trinh sát Scout và cảm tử Kamikaze đã chặn lối. Hãy tiêu diệt đủ 40 quái để mở đường!",
            ),
        ],
    },
    "stage_1_outro": {
        "title": "HOÀN THÀNH MÀN 1 - VÀNH ĐAI THIÊN THẠCH",
        "subtitle": "ĐƯỜNG VÀO CĂN CỨ XERON ĐÃ MỞ",
        "slides": [
            (
                "PHI CÔNG KAI",
                "player_ship",
                "Đội quân trinh sát đã bị quét sạch! Hệ thống radar vừa bắt được tín hiệu Lõi Thiên Hà phát ra từ Căn Cứ Xeron.",
            ),
            (
                "TỔNG CHỈ HUY THIÊN HÀ",
                "shooter",
                "Cẩn thận Kai! Phía trước là Căn Cứ Xeron với nhiều loại tàu địch hỏa lực mạnh và bọc giáp dày. Chuẩn bị xuất kích Màn 2!",
            ),
        ],
    },
    "stage_2_intro": {
        "title": "MÀN 2 - CĂN CỨ XERON",
        "subtitle": f"NHIỆM VỤ: TIÊU DIỆT {STAGE_CONFIG[2]['target_kills']} QUÁI (4 WAVE)",
        "slides": [
            (
                "PHI CÔNG KAI",
                "player_ship",
                "Tôi đã xâm nhập vào Căn Cứ Xeron của Đế chế Hắc Ám. Hỏa lực phòng thủ ở đây dày đặc hơn rất nhiều!",
            ),
            (
                "HỆ THỐNG RADAR",
                "tank",
                "Cảnh báo: Xuất hiện Shooter bắn đạn liên tục và Tank thiết giáp máu cao. Hãy tiêu diệt 50 quái để truy tìm vị trí Lõi Thiên Hà!",
            ),
        ],
    },
    "stage_2_outro": {
        "title": "HOÀN THÀNH MÀN 2 - CĂN CỨ XERON",
        "subtitle": "ĐÃ XÁC ĐỊNH VỊ TRÍ LÕI THIÊN HÀ",
        "slides": [
            (
                "HỆ THỐNG RADAR",
                "player_ship",
                "Giải mã thành công! Lõi Thiên Hà đang bị giam giữ tại Hành Tinh Bóng Tối — tổng hành dinh của thủ lĩnh Dark Emperor.",
            ),
            (
                "PHI CÔNG KAI",
                "dark_emperor",
                "Không còn đường lùi nữa. Tôi sẽ tiến thẳng đến Hành Tinh Bóng Tối cho trận chiến cuối cùng!",
            ),
        ],
    },
    "stage_3_intro": {
        "title": "MÀN 3 - TRẬN CHIẾN CUỐI CÙNG",
        "subtitle": f"NHIỆM VỤ: DIỆT {STAGE_CONFIG[3]['target_kills']} QUÁI & HẠ BOSS DARK EMPEROR",
        "slides": [
            (
                "PHI CÔNG KAI",
                "elite",
                "Hành Tinh Bóng Tối ở ngay trước mắt! Toàn bộ quân tinh nhuệ Elite, Tank và Shooter đang dốc lực ngăn cản.",
            ),
            (
                "DARK EMPEROR",
                "dark_emperor",
                "Kẻ phàm trần to gan! Nếu ngươi vượt qua được 50 chiến hạm của ta, hãy đối mặt với cơn thịnh nộ của Hoàng Đế Bóng Tối!",
            ),
        ],
    },
    "boss_appearance": {
        "title": "!!! CẢNH BÁO BOSS XUẤT HIỆN !!!",
        "subtitle": "CHÚA TỂ HẮC ÁM - DARK EMPEROR ĐANG TIẾN ĐẾN",
        "boss_warning_style": True,
        "slides": [
            (
                "HỆ THỐNG",
                "energy_burst",
                "CẢNH BÁO! Phát hiện nguồn năng lượng cực lớn đang tiến đến!",
            ),
            (
                "KAI",
                "player_ship",
                "Không thể nào... Đây chính là thủ lĩnh của Đế chế Hắc Ám!",
            ),
            (
                "CHÚA TỂ HẮC ÁM",
                "dark_emperor",
                "Ngươi đã phá hủy quân đội của ta. Nhưng đây sẽ là nơi kết thúc của ngươi!",
            ),
            (
                "KAI",
                "player_ship",
                "Ta sẽ không để ngươi hủy diệt thiên hà! Trận chiến cuối cùng bắt đầu!",
            ),
        ],
    },
    "ending": {
        "title": "HỒI KẾT - GIẢI CỨU THIÊN HÀ",
        "subtitle": "CHIẾN THẮNG HOÀN TOÀN",
        "slides": [
            (
                "HỆ THỐNG RADAR",
                "dark_emperor",
                "Dark Emperor đã bị tiêu diệt! Nguồn năng lượng hắc ám của Đế chế Hắc Ám đang sụp đổ hoàn toàn.",
            ),
            (
                "PHI CÔNG KAI",
                "player_ship",
                "Tôi đã phá hủy pháo đài bóng tối và thu hồi an toàn Lõi Thiên Hà! Ánh sáng đã trở lại với nền văn minh loài người.",
            ),
            (
                "TỔNG CHỈ HUY THIÊN HÀ",
                "player_ship",
                "Cảm ơn anh, Chiến Binh Không Gian Kai! Tên tuổi của anh sẽ mãi được khắc ghi trên bầu trời ngân hà!",
            ),
        ],
    },
}


# Thong so chinh xac 7 ky nang lay truc tiep tu game/state.py & game/gameplay.py
SKILL_GUIDE_LIST = [
    {
        "name": "LASER KÉP (Bắn Laser)",
        "icon": "buff_triple_shot",
        "color": CYAN,
        "gesture": "Tay phải: Xòe 5 ngón mở rộng (Phím: SPACE)",
        "desc": "Bắn 2 luồng laser xanh song song lên trên (thành 3 tia khi có buff Bắn Ba).",
        "damage": "1.0 / tia (x2 tia, tăng theo buff Sát Thương)",
        "cooldown": "0.3 giây (giảm khi có buff Tốc Độ Bắn / Giảm Hồi Chiêu)",
        "duration": "Bắn liên tục khi giữ cử chỉ",
        "condition": "Sẵn sàng ngay, không cần điều kiện",
    },
    {
        "name": "KHIÊN NĂNG LƯỢNG",
        "icon": "buff_shield",
        "color": CYAN,
        "gesture": "Tay phải: Nắm chặt bàn tay (Phím: C)",
        "desc": "Tạo màng chắn lục giác giảm 100% sát thương từ đạn, quái và thiên thạch.",
        "damage": "0 (Phòng thủ tuyệt đối)",
        "cooldown": "10 giây",
        "duration": "3 giây (tăng thêm +2s đến +4s với buff Khiên Nâng Cấp)",
        "condition": "Hết thời gian hồi chiêu",
    },
    {
        "name": "TÊN LỬA TRUY ĐUỔI",
        "icon": "buff_rocket_icon",
        "color": ORANGE,
        "gesture": "Tay phải: Chụm ngón cái & ngón trỏ (Phím: X)",
        "desc": "Phóng tên lửa tự động khóa và truy đuổi quái hoặc Boss gần nhất (2 quả với Tên Lửa Đôi).",
        "damage": "18 sát thương / quả (tăng với buff Tên Lửa Mạnh)",
        "cooldown": "5 giây",
        "duration": "Bay truy đuổi đến khi trúng mục tiêu",
        "condition": "Hết thời gian hồi chiêu",
    },
    {
        "name": "SÉT NĂNG LƯỢNG (Sấm Sét)",
        "icon": "lightning_effect",
        "color": BLUE,
        "gesture": "Tay phải: Giơ 3 ngón tay (Phím: E)",
        "desc": "Phóng tia sét dây chuyền đánh trúng đồng thời tối đa 4 quái gần nhất và Boss.",
        "damage": "8.5 / quái • 30 lên Boss (nhân hệ số sát thương)",
        "cooldown": "12 giây",
        "duration": "Tác dụng tức thì",
        "condition": "Hết thời gian hồi chiêu",
    },
    {
        "name": "BOM KHÔNG GIAN",
        "icon": "vortex_1",
        "color": PURPLE,
        "gesture": "Tay phải: Giơ 4 ngón tay, gập ngón cái (Phím: Q)",
        "desc": "Kích nổ sóng xung kích toàn màn hình, gây sát thương diện rộng và xóa sạch đạn địch.",
        "damage": "14 toàn bộ quái • 48 lên Boss (nhân hệ số sát thương)",
        "cooldown": "20 giây",
        "duration": "Tác dụng tức thì toàn màn hình",
        "condition": "Hết thời gian hồi chiêu",
    },
    {
        "name": "DỊCH CHUYỂN (Lướt Né)",
        "icon": "buff_speed",
        "color": GREEN,
        "gesture": "Tay phải: Vuốt nhanh sang trái/phải (Phím: F / LSHIFT)",
        "desc": "Dịch chuyển tức thời 185px theo hướng vuốt kèm cổng xoáy tím để né đạn nguy hiểm.",
        "damage": "0 (Cơ động & né đòn)",
        "cooldown": "8 giây",
        "duration": "Miễn nhiễm sát thương thoáng qua 0.45 giây",
        "condition": "Hết thời gian hồi chiêu",
    },
    {
        "name": "ULTIMATE: HỦY DIỆT THIÊN HÀ",
        "icon": "energy_burst",
        "color": YELLOW,
        "gesture": "Đủ 100%: Giữ tay phải ổn định 1.5 giây (Phím: R)",
        "desc": "Gọi 5 cột laser thiên hà quét toàn màn hình, xóa sạch đạn địch & thiên thạch.",
        "damage": "35 toàn bộ quái • 120 lên Boss (nhân hệ số sát thương)",
        "cooldown": "Tiêu hao 100% năng lượng Ultimate",
        "duration": "Hiệu ứng toàn màn hình (~1 giây)",
        "condition": "Tích đủ 100% năng lượng (+5% quái thường, +8% quái mạnh, +1.5% trúng Boss)",
    },
]


# Thong tin 5 loai quai thuong/tinh nhue lay chinh xac tu ENEMY_TYPES trong game/state.py
ENEMY_GUIDE_LIST = [
    {
        "key": "scout",
        "name": "SCOUT (Quái trinh sát)",
        "sprite": "scout",
        "color": RED,
        "hp": "Cơ bản 2 HP (Màn 1: 2 • Màn 2: 2.5 • Màn 3: 3+)",
        "damage": "Va chạm 15 HP (tăng theo màn)",
        "speed": "Bình thường (x1.0)",
        "attack": "Xếp hàng trên, lướt ngang áp sát, ít gây áp lực đạn.",
        "difficulty": "Dễ (Màn 1, 2, 3)",
        "exp": "10 EXP • 10 Điểm",
    },
    {
        "key": "kamikaze",
        "name": "KAMIKAZE (Quái cảm tử)",
        "sprite": "kamikaze",
        "color": GREEN,
        "hp": "Cơ bản 2 HP (Màn 1: 2 • Màn 2: 2.5 • Màn 3: 3+)",
        "damage": "Lao va chạm 20 HP (tăng theo màn)",
        "speed": "Rất nhanh (x1.55)",
        "attack": "Khóa vị trí phi thuyền và lao thẳng cảm tử tốc độ cao.",
        "difficulty": "Trung bình (Màn 1, 2, 3)",
        "exp": "10 EXP • 15 Điểm",
    },
    {
        "key": "shooter",
        "name": "SHOOTER (Quái bắn đạn)",
        "sprite": "shooter",
        "color": PURPLE,
        "hp": "Cơ bản 3.5 HP (Màn 2: 4.4 • Màn 3: 5.3+)",
        "damage": "Đạn laser tím 8 HP (tăng theo màn)",
        "speed": "Bình thường (x1.0)",
        "attack": "Giữ vị trí hàng trên và bắn laser tím xuống liên tục.",
        "difficulty": "Trung bình - Khá (Màn 2, 3)",
        "exp": "20 EXP • 20 Điểm",
    },
    {
        "key": "tank",
        "name": "TANK (Quái thiết giáp)",
        "sprite": "tank",
        "color": CYAN,
        "hp": "Rất cao: Cơ bản 7 HP (Màn 2: 8.8 • Màn 3: 10.5+)",
        "damage": "Đạn plasma 10 HP (tăng theo màn)",
        "speed": "Chậm (x0.55)",
        "attack": "Chịu đòn cực tốt, bắn cầu plasma sát thương cao.",
        "difficulty": "Khó (Màn 2, 3)",
        "exp": "20 EXP • 25 Điểm",
    },
    {
        "key": "elite",
        "name": "ELITE (Quái tinh anh)",
        "sprite": "elite",
        "color": YELLOW,
        "hp": "Rất cao: Cơ bản 8 HP (Màn 3: 12+ HP)",
        "damage": "Đạn quạt 3 tia 9 HP / tia (tăng theo màn)",
        "speed": "Nhanh (x1.15)",
        "attack": "Có hào quang vàng nhận diện, bắn cùng lúc 3 đạn hình quạt.",
        "difficulty": "Rất khó (Chỉ có ở Màn 3)",
        "exp": "20 EXP • 35 Điểm",
    },
]

# Thong tin chi tiet Boss cuoi lay chinh xac tu game/state.py & game/gameplay.py
BOSS_GUIDE_INFO = {
    "name": "DARK EMPEROR (Hoàng Đế Bóng Tối)",
    "sprite": "dark_emperor",
    "max_hp": 600,
    "difficulty": "BOSS CUỐI - MÀN 3 (Xuất hiện sau khi hạ 50 quái)",
    "phases": [
        (
            "GIAI ĐOẠN 1 (100% -> 66% HP)",
            RED,
            "Di chuyển ngang tốc độ 3, bắn tia Boss Laser đơn (10 sát thương) mỗi 0.95 giây.",
        ),
        (
            "GIAI ĐOẠN 2 (66% -> 33% HP)",
            ORANGE,
            "Tăng tốc độ 4, bắn quạt 5 cầu lửa (9 sát thương) và triệu hồi quái Scout/Kamikaze (tối đa 4 con).",
        ),
        (
            "GIAI ĐOẠN 3 (33% -> 0% HP - CUỒNG NỘ)",
            PURPLE,
            "Tốc độ 6, xả 3 cầu lửa liên tục (0.6s/lần) và tung đòn mạnh 3 tia Boss Laser (14 sát thương) mỗi 3 giây.",
        ),
    ],
    "tips": [
        "Dùng Dịch Chuyển (vuốt tay phải / phím F) để lách khỏi loạt 3 tia Boss Laser ở Giai đoạn 3.",
        "Bật Khiên Năng Lượng (nắm tay / phím C) khi Boss bắn quạt 5 cầu lửa dày đặc.",
        "Giữ Bom Không Gian (4 ngón / Q) hoặc Ultimate (R) để vừa gây sát thương cực lớn vừa xóa đạn & quái triệu hồi.",
    ],
    "rewards": "+100 EXP • +300 Điểm (nhân theo buff Vàng May Mắn) • Thu hồi Lõi Thiên Hà & Mở Kết Thúc!",
}
