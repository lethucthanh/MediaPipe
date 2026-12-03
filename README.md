# CHIẾN BINH KHÔNG GIAN (Space Warrior)

> Dự án game bắn máy bay không gian 2D phong cách **Pixel Art** điều khiển bằng **cử chỉ hai tay qua Webcam (MediaPipe Hands)**, xây dựng bằng Python & Pygame.

---

## 1. Tên dự án

**CHIẾN BINH KHÔNG GIAN** (`MediaPipe`)

---

## 2. Giới thiệu game

**CHIẾN BINH KHÔNG GIAN** là trò chơi hành động bắn súng không gian 2D nơi bạn vào vai phi công điều khiển chiến cơ **Star Fighter** chiến đấu qua 3 chiến dịch vũ trụ để ngăn chặn hạm đội xâm lược và tiêu diệt Boss cuối **Dark Emperor**.

Điểm nổi bật của trò chơi là khả năng **điều khiển đồng thời bằng 2 bàn tay qua webcam** thông qua OpenCV + MediaPipe Hands:
- **Tay trái**: Điều khiển vị trí phi thuyền mượt mà (và giơ 1–3 ngón tay để chọn nâng cấp khi lên cấp).
- **Tay phải**: Thực hiện 7 cử chỉ để kích hoạt các kỹ năng chiến đấu và tuyệt chiêu Ultimate.
- Ngoài ra, game luôn hỗ trợ đầy đủ **bàn phím và chuột** làm phương án dự phòng khi không có webcam.

---

## 3. Công nghệ sử dụng

- **Ngôn ngữ**: Python 3.11
- **Game Engine & Đồ họa 2D**: `pygame` (`2.6.1`)
- **Xử lý hình ảnh & Webcam**: `opencv-python` (`4.11.0.86`)
- **Nhận diện cử chỉ hai bàn tay**: `mediapipe` (`0.10.21` — `mp.solutions.hands`)
- **Tính toán mảng & tách sprite**: `numpy` (`1.26.4`)

---

## 4. Các chức năng chính

- **Điều khiển 2 tay tách biệt qua MediaPipe Hands**: Phân biệt tay trái / tay phải chính xác kể cả khi bật lật gương webcam; lọc nhiễu & vùng chết (deadzone) giúp phi thuyền di chuyển mượt, không giật rung.
- **Hệ thống 7 kỹ năng chiến đấu & Ultimate**: Có biểu tượng, thanh hồi chiêu, năng lượng Ultimate và hiệu ứng hình ảnh riêng.
- **Hệ thống EXP, Cấp độ (không giới hạn) & 13 loại Buff**: Tạm dừng khi lên cấp, chọn 1 trong 3 thẻ nâng cấp ngẫu nhiên bằng **1–3 ngón tay trái** (giữ 0,6 giây) hoặc chuột / phím `1, 2, 3`.
- **3 màn chơi (mở sẵn để chọn tự do) + 4 Wave mỗi màn + 6 loại kẻ địch & Boss cuối 3 giai đoạn**.
- **Hệ thống Cốt truyện & Bách khoa Giới thiệu** ngay trong game: Cách chơi & kỹ năng, thông tin Buff, thông tin Quái & Boss, xem lại cốt truyện.
- **Lưu tiến trình tự động**: Lưu cấp độ, EXP, máu tối da, điểm số và lịch sử nâng cấp vào `save_game.json`.
- **Hiển thị linh hoạt**: Hỗ trợ thay đổi kích thước cửa sổ, toàn màn hình (`F11` / `Alt+Enter`) và đổi góc khung camera (`V` hoặc click khung webcam).

---

## 5. Điều khiển bằng hai tay MediaPipe

### Trong trận chiến (`PLAYING`)

| Bàn tay | Vai trò | Cách điều khiển |
| :--- | :--- | :--- |
| **Tay trái** | Di chuyển phi thuyền | Đưa tâm lòng bàn tay trái sang trái / phải / lên / xuống / về giữa màn hình. Nếu tạm mất tín hiệu tay trái, phi thuyền giữ nguyên vị trí. |
| **Tay phải** | Kích hoạt kỹ năng | Thực hiện các cử chỉ riêng biệt (xòe tay, nắm tay, chụm 2 ngón, giơ 3 ngón, giơ 4 ngón, vuốt ngang, giữ tay 1,5s cho Ultimate). |

### Khi lên cấp (`LEVEL UP - CHỌN NÂNG CẤP`)

Trận chiến, hồi chiêu và thời gian buff tạm dừng hoàn toàn. Tay phải bị vô hiệu hóa để tránh kích hoạt nhầm kỹ năng:
- **Tay trái giơ 1 ngón (ngón trỏ)** và giữ **0,6 giây**: Chọn **Thẻ 1**.
- **Tay trái giơ 2 ngón (trỏ + giữa)** và giữ **0,6 giây**: Chọn **Thẻ 2**.
- **Tay trái giơ 3 ngón (trỏ + giữa + áp út)** và giữ **0,6 giây**: Chọn **Thẻ 3**.
- Bỏ qua ngón cái và ngón út (giơ 0 hoặc 4–5 ngón sẽ không chọn thẻ). Hủy tiến trình ngay lập tức nếu rời tay hoặc đổi số ngón.

### Điều khiển bàn phím & chuột (dự phòng)

| Phím / Thao tác | Chức năng |
| :--- | :--- |
| `W / A / S / D` hoặc `↑ ↓ ← →` | Di chuyển phi thuyền |
| `Space` | Bắn Laser kép |
| `C` | Khiên năng lượng |
| `X` | Tên lửa truy đuổi |
| `E` | Sét năng lượng |
| `Q` | Bom không gian |
| `F` | Dịch chuyển tức thời |
| `R` | Ultimate – Hủy diệt thiên hà (khi đủ 100% năng lượng) |
| `1` / `2` / `3` hoặc nhấp chuột | Chọn thẻ Buff khi lên cấp |
| `V` | Đổi góc / ẩn khung webcam |
| `F11` / `Alt + Enter` | Bật / tắt toàn màn hình |
| `ESC` | Tạm dừng / Quay lại |

---

## 6. Hệ thống kỹ năng

| Kỹ năng | Cử chỉ tay phải | Phím tắt | Hồi chiêu | Công dụng |
| :--- | :--- | :---: | :---: | :--- |
| **Laser kép** | Xòe bàn tay phải (5 ngón) | `Space` | `0,3s` | Bắn 2 tia laser song song (3 tia khi có buff Bắn Ba) |
| **Khiên năng lượng** | Nắm tay phải | `C` | `10s` | Tạo lá chắn bảo vệ miễn nhiễm sát thương trong `3s` |
| **Tên lửa truy đuổi** | Chụm ngón cái & ngón trỏ | `X` | `5s` | Phóng tên lửa tự động khóa mục tiêu & phát nổ diện rộng |
| **Sét năng lượng** | Giơ 3 ngón tay | `E` | `12s` | Giật chuỗi sét năng lượng xuyên qua nhiều quái vật |
| **Bom không gian** | Giơ 4 ngón tay | `Q` | `20s` | Sóng nổ năng lượng toàn màn hình, quét đạn địch & gây sát thương lớn |
| **Dịch chuyển** | Vuốt tay phải sang trái / phải | `F` | `8s` | Lướt tức thời né đạn kèm trạng thái bất tử ngắn |
| **Ultimate: Hủy diệt thiên hà** | Đủ `100%` năng lượng + giữ tay phải `1,5s` | `R` | Nạp 100% | Phóng chùm năng lượng hủy diệt quét sạch chiến trường & gây sát thương cực lớn lên Boss |

---

## 7. Hệ thống EXP và Buff

### Kinh nghiệm & Cấp độ
- **Quái thường**: `+10 EXP`
- **Quái mạnh (Tank / Elite)**: `+20 EXP`
- **Boss cuối**: `+100 EXP`
- Không giới hạn cấp độ; mỗi cấp tiếp theo yêu cầu nhiều EXP hơn cấp trước (`100 + (level - 1) × 50`).
- Quái bị tiêu diệt còn có tỷ lệ `20%` rơi vật phẩm Buff trực tiếp trên chiến trường.

### 13 loại Buff & Nâng cấp

| Buff | Công dụng | Hiệu lực |
| :--- | :--- | :--- |
| **Khiên Bảo Vệ** | Miễn nhiễm 100% sát thương (cộng dồn gia hạn `+5s`, tối đa `20s`) | `10 giây` |
| **Tăng Máu Tối Đa** | `+25 HP` tối đa và hồi ngay `+25 HP` | Vĩnh viễn (tối đa `300 HP`) |
| **Bắn Ba** | Bắn 3 luồng laser cùng lúc (cộng dồn tăng sát thương đạn) | Hết màn |
| **Tăng Tốc** | `+50%` tốc độ di chuyển (tối đa `+100%`) | `15 giây` |
| **Hồi Máu** | Hồi ngay `+30 HP` | Tức thì |
| **Tăng Sát Thương** | `+50%` sát thương đạn laser (tối đa `+150%`) | `15 giây` |
| **Tên Lửa Mạnh** | `+50%` sát thương tên lửa (tối đa `+150%`) | Hết màn |
| **Tăng Tốc Độ Bắn** | `-50%` thời gian chờ bắn (tối đa `-70%`) | `15 giây` |
| **Vàng May Mắn** | `+50%` điểm thưởng khi diệt quái (tối đa `+150%`) | Hết màn |
| **Tăng Kinh Nghiệm** | `+50%` EXP nhận từ quái & Boss (tối đa `+150%`) | `15 giây` |
| **Giảm Hồi Chiêu** | `-25%` thời gian hồi mọi kỹ năng (tối đa `-50%`) | Hết màn |
| **Khiên Nâng Cấp** | `+2 giây` thời gian duy trì khiên (tối đa `+4 giây`) | Hết màn |
| **Tên Lửa Đôi** | Phóng 2 tên lửa truy đuổi cùng lúc (cộng dồn tăng sát thương tên lửa) | Hết màn |

---

## 8. Ba màn chơi và Boss cuối

Cả 3 màn chơi đều được mở sẵn trong mục **CHỌN MÀN CHƠI** để người chơi có thể trải nghiệm tự do:

| Màn | Tên chiến dịch | Độ khó | Số quái cần diệt | Tối đa cùng lúc | Các loại quái |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **Màn 1** | **Vành Đai Thiên Thạch** | Dễ | `40 quái` (4 Wave) | `5` | Scout, Kamikaze |
| **Màn 2** | **Căn Cứ Xeron** | Trung bình | `50 quái` (4 Wave) | `8` | Scout, Kamikaze, Shooter, Tank |
| **Màn 3** | **Trận Chiến Cuối Cùng** | Khó | `50 quái` (4 Wave) + **Boss** | `10` | Scout, Kamikaze, Shooter, Tank, Elite + **Dark Emperor** |

### Boss cuối: **Dark Emperor**
- Chỉ xuất hiện ở **Màn 3** sau khi tiêu diệt đủ `50/50` quái thường và dọn sạch chiến trường, kèm cảnh báo `!!! BOSS WARNING !!!` và đoạn cốt truyện chạm trán Boss.
- Chiến đấu qua **3 giai đoạn (Phase 1 → Phase 2 → Phase 3)** với các đòn tấn công đa dạng: bắn đạn tỏa quạt, tia laser hạng nặng, mưa cầu năng lượng và triệu hồi tàu hộ vệ.

---

## 9. Hướng dẫn cài đặt thư viện

> **Khuyến nghị**: Sử dụng **Python 3.11** (tương thích ổn định nhất với `mediapipe==0.10.21`).

### Bước 1: Tải mã nguồn về máy
```bash
git clone https://github.com/lethucthanh/MediaPipe.git
cd MediaPipe
```

### Bước 2: Tạo môi trường ảo Python 3.11 (khuyến nghị)
- **Windows (PowerShell)**:
  ```powershell
  py -3.11 -m venv .venv311
  .\.venv311\Scripts\Activate.ps1
  ```
- **macOS / Linux**:
  ```bash
  python3.11 -m venv .venv311
  source .venv311/bin/activate
  ```

### Bước 3: Cài đặt thư viện từ `requirements.txt`
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 10. Hướng dẫn chạy game

Từ thư mục gốc của dự án, chạy file chính `chien_binh_khong_gian.py`:

```bash
python chien_binh_khong_gian.py
```

- Nếu có webcam, game tự động bật nhận diện hai tay bằng MediaPipe Hands.
- Nếu máy không có webcam hoặc chưa bật camera, game tự động chuyển sang chế độ bàn phím & chuột để vẫn chơi bình thường.
- Các script phụ đi kèm trong dự án:
  - `main.py` & `hand_tracking.py`: Script demo kiểm tra nhận diện bàn tay cơ bản bằng OpenCV + MediaPipe.
  - `tach_sprite.py`: Công cụ tách các ảnh sprite từ `assets/sprite_sheet.jpg`.

---

## 11. Cấu trúc thư mục dự án

```text
MediaPipe/
├── chien_binh_khong_gian.py   # File chính khởi chạy game CHIẾN BINH KHÔNG GIAN
├── main.py                    # Script test nhận diện bàn tay độc lập
├── hand_tracking.py           # Module nhận diện tay cơ bản cho script test
├── tach_sprite.py             # Script tách sprite Pixel Art từ sprite sheet
├── requirements.txt           # Danh sách thư viện Python cần cài đặt
├── README.md                  # Tài liệu giới thiệu & hướng dẫn dự án
├── HUONG_DAN_CHOI.txt         # Hướng dẫn chơi nhanh
├── README.txt                 # Danh mục tài nguyên sprite Pixel Art
├── .gitignore                 # Cấu hình bỏ qua môi trường ảo, cache & file tạm
├── game/                      # Mã nguồn lõi của game (kiến trúc module)
│   ├── __init__.py
│   ├── config.py              # Hằng số màn hình, màu sắc, cấu hình 3 màn chơi & UI
│   ├── display.py             # Quản lý cửa sổ, scale độ phân giải & toàn màn hình
│   ├── hand_controller.py     # Nhận diện 2 tay MediaPipe (di chuyển, 7 kỹ năng, chọn Level Up)
│   ├── state.py               # Quản lý trạng thái game, EXP, cấp độ, Wave, Boss & Buff
│   ├── gameplay.py            # Vòng lặp cập nhật chiến đấu, kỹ năng, va chạm & sự kiện
│   ├── buffs.py               # Định nghĩa 13 loại Buff & công thức cộng dồn
│   ├── sprites.py             # Trình tải và quản lý ảnh Pixel Art + animation
│   ├── renderer.py            # Vẽ toàn bộ giao diện, HUD, hiệu ứng, Level Up & webcam
│   ├── intro_views.py         # Màn hình Giới thiệu (Cách chơi, Buff, Quái & Boss) & Cốt truyện
│   ├── story_data.py          # Dữ liệu cốt truyện, bảng kỹ năng và hồ sơ quái/Boss
│   └── save_system.py         # Lưu và tải tiến trình người chơi (save_game.json)
└── assets/                    # Tài nguyên hình ảnh Pixel Art (PNG nền trong suốt)
    ├── sprite_sheet.jpg       # Bảng sprite gốc
    ├── player/                # Phi thuyền người chơi
    ├── enemies/               # Các loại máy bay địch
    ├── boss/                  # Boss cuối Dark Emperor
    ├── bullets/               # Đạn laser & năng lượng (kèm frame animation)
    ├── missiles/              # Tên lửa nhỏ & lớn (kèm frame animation)
    ├── buffs/                 # Biểu tượng các loại Buff
    ├── effects/               # Hiệu ứng cháy nổ & khiên năng lượng
    ├── sprites/               # Sprite tổng hợp các tàu chiến
    └── ui/                    # Thành phần giao diện (tim, nút bấm, thanh trạng thái)
```
