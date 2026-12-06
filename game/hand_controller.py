"""
Bo dieu khien hai ban tay doc lap bang MediaPipe Hands + OpenCV cho
ALIEN HUNTER - ABANDONED SPACE STATION:

PHAN BIET HAI TAY (KHONG dung vi tri trai/phai anh):
- Dung truc tiep ket qua multi_handedness cua MediaPipe + xu ly lat ngang webcam (flip_mirror).
- Theo doi tay trai & tay phai hoan toan doc lap; khong nham 5 ngon tay trai thanh ban va nguoc lai.

CHUC NANG CHUAN:
- TAY TRAI GIO 1 NGON TRO (ngon tro duoi, 4 ngon con lai gap):
  * Theo doi dau ngon tro (Landmark #8) so voi tam camera -> Di chuyen 8 huong nhanh, muot, it tre!
  * Deadzone nho (0.045), loc toa do nhe (alpha=0.62), mat tay / doi cu chi -> dung ngay!
- TAY TRAI GIO DU 5 NGON:
  * Xac nhan on dinh qua 3 frame lien tiep -> Kich hoat NHAT 1 VAT PHAM gan nhan vat.
  * Khoa chong lap: phai dua tay ve trang thai khac roi xoe 5 ngon lai moi nhat tiep!
- TAY PHAI GIO DU 5 NGON:
  * Xac nhan on dinh qua 2 frame -> Ban sung Plasma lien tuc.
- TAY PHAI KHONG DU 5 NGON / MAT TAY:
  * Ngung ban lap tuc (KHONG bao gio tu dong ban).
"""

import math
import os
import cv2
import mediapipe as mp
import pygame

from game.config import WEBCAM_SIZE
from game.object_detector import SpaceObjectDetector


def _dist2d(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def _palm_scale(lm):
    return max(0.04, _dist2d(lm[0], lm[9]))


def _is_finger_extended(lm, tip_idx, pip_idx, mcp_idx):
    wrist = lm[0]
    d_tip_w = _dist2d(lm[tip_idx], wrist)
    d_pip_w = _dist2d(lm[pip_idx], wrist)
    d_tip_m = _dist2d(lm[tip_idx], lm[mcp_idx])
    d_pip_m = _dist2d(lm[pip_idx], lm[mcp_idx])
    return (d_tip_w > d_pip_w * 1.11) and (d_tip_m > d_pip_m * 1.28)


def _is_finger_folded(lm, tip_idx, pip_idx, mcp_idx):
    wrist = lm[0]
    scale = _palm_scale(lm)
    d_tip_w = _dist2d(lm[tip_idx], wrist)
    d_pip_w = _dist2d(lm[pip_idx], wrist)
    d_tip_m = _dist2d(lm[tip_idx], lm[mcp_idx])
    return (d_tip_w < d_pip_w * 1.06) or (d_tip_m < scale * 0.65)


def _is_thumb_extended(lm):
    scale = _palm_scale(lm)
    d_tip_pinky = _dist2d(lm[4], lm[17])
    d_ip_pinky = _dist2d(lm[3], lm[17])
    d_tip_idx_mcp = _dist2d(lm[4], lm[5])
    return (d_tip_pinky > d_ip_pinky * 1.09) and (d_tip_idx_mcp > scale * 0.42)


def phan_loai_tay_trai(landmarks):
    """
    Phan loai cu chi TAY TRAI:
    - "index_move" : CHI ngon tro (LM8) duoi thang, 4 ngon con lai (cai, giua, ap ut, ut) gap xuong -> DI CHUYEN
    - "open_5"     : Ca 5 ngon deu gio len -> NHAT VAT PHAM GAN NHAN VAT
    - "other"      : Cac tu the khac -> DUNG DI CHUYEN & reset khoa nhat do
    Tra ve (gesture, finger_count).
    """
    lm = landmarks.landmark
    thumb_ext = _is_thumb_extended(lm)
    idx_ext = _is_finger_extended(lm, 8, 6, 5)
    mid_ext = _is_finger_extended(lm, 12, 10, 9)
    ring_ext = _is_finger_extended(lm, 16, 14, 13)
    pinky_ext = _is_finger_extended(lm, 20, 18, 17)

    mid_fold = _is_finger_folded(lm, 12, 10, 9)
    ring_fold = _is_finger_folded(lm, 16, 14, 13)
    pinky_fold = _is_finger_folded(lm, 20, 18, 17)

    total = int(thumb_ext) + int(idx_ext) + int(mid_ext) + int(ring_ext) + int(pinky_ext)

    if thumb_ext and idx_ext and mid_ext and ring_ext and pinky_ext:
        return "open_5", 5
    if idx_ext and (not thumb_ext) and (not mid_ext) and (not ring_ext) and (not pinky_ext) and mid_fold and ring_fold and pinky_fold:
        return "index_move", 1
    return "other", total


def phan_loai_tay_phai(landmarks):
    """
    Phan loai cu chi TAY PHAI:
    - "fire_5" : Ca 5 ngon gio len -> BAN PLASMA LIEN TUC
    - "stop"   : < 5 ngon -> NGUNG BAN NGAY
    """
    lm = landmarks.landmark
    thumb = _is_thumb_extended(lm)
    idx = _is_finger_extended(lm, 8, 6, 5)
    mid = _is_finger_extended(lm, 12, 10, 9)
    ring = _is_finger_extended(lm, 16, 14, 13)
    pinky = _is_finger_extended(lm, 20, 18, 17)
    total = int(thumb) + int(idx) + int(mid) + int(ring) + int(pinky)
    if thumb and idx and mid and ring and pinky:
        return "fire_5", 5
    return "stop", total


def ve_khung_xuong_ban_tay(bgr_frame, hand_landmarks, color=(70, 235, 255), highlight_index_tip=False):
    h, w = bgr_frame.shape[:2]
    lms = hand_landmarks.landmark
    conns = [
        (0, 1), (1, 2), (2, 3), (3, 4),
        (0, 5), (5, 6), (6, 7), (7, 8),
        (5, 9), (9, 10), (10, 11), (11, 12),
        (9, 13), (13, 14), (14, 15), (15, 16),
        (13, 17), (17, 18), (18, 19), (19, 20), (0, 17),
    ]
    for a, b in conns:
        p1 = (int(lms[a].x * w), int(lms[a].y * h))
        p2 = (int(lms[b].x * w), int(lms[b].y * h))
        cv2.line(bgr_frame, p1, p2, color, 2, cv2.LINE_AA)
    for i, lm in enumerate(lms):
        pt = (int(lm.x * w), int(lm.y * h))
        if highlight_index_tip and i == 8:
            cv2.circle(bgr_frame, pt, 7, (68, 255, 150), -1)
            cv2.circle(bgr_frame, pt, 10, (255, 255, 255), 2)
        else:
            cv2.circle(bgr_frame, pt, 3, (255, 255, 255), -1)


class HandController:
    """Quan ly webcam OpenCV, MediaPipe Hands 2 tay doc lap (theo handedness) & AI ObjectDetector."""

    HANDEDNESS_MIN_SCORE = 0.62
    # Giam deadzone & giam do tre lam muot de phan hoi nhanh, nhay va khong rung
    LEFT_DEADZONE = 0.045
    LEFT_MAX_DEFLECT = 0.22
    LEFT_SMOOTH_ALPHA = 0.62
    LEFT_OPEN5_CONFIRM_FRAMES = 2
    RIGHT_FIRE_CONFIRM_FRAMES = 2
    RECONNECT_INTERVAL_MS = 3000

    def __init__(self, flip_mirror=True, swap_handedness=False):
        self.flip_mirror = flip_mirror
        self.swap_handedness = swap_handedness
        self.camera = None
        self.camera_ok = False
        self._last_reconnect_ms = 0
        self._read_fail_count = 0

        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            model_complexity=0,
            min_detection_confidence=0.68,
            min_tracking_confidence=0.62,
        )

        self.object_detector = SpaceObjectDetector()

        # Trang thai TAY TRAI (1 ngon tro = di chuyen | 5 ngon = nhat vat pham 1 lan)
        self.left_found = False
        self.left_smooth_pos = None
        self.left_move_vec = (0.0, 0.0)
        self.left_gesture = "no_hand"
        self.left_status_text = "CHƯA THẤY TAY TRÁI (WASD)"
        self._left_open5_streak = 0
        self._left_pickup_locked = False  # Phai ha khoi 5 ngon roi xoe lai moi nhat tiep

        # Trang thai TAY PHAI (5 ngon = ban Plasma | <5 ngon / mat tay = ngung ban)
        self.right_found = False
        self.right_fingers = 0
        self.right_firing = False
        self.right_confirmed_gesture = "no_hand"
        self._right_fire_streak = 0
        self.gesture_text = "NGỪNG BẮN (CHƯA THẤY TAY PHẢI)"

        self.webcam_surface = None
        self.webcam_large_surface = None
        self._open_camera()

    def _open_camera(self):
        if self.camera is not None:
            try:
                self.camera.release()
            except Exception:
                pass
            self.camera = None

        cam = None
        if os.name == "nt":
            try:
                cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)
                if not cam.isOpened():
                    cam.release()
                    cam = None
            except Exception:
                cam = None
        if cam is None:
            try:
                cam = cv2.VideoCapture(0)
            except Exception:
                cam = None

        self.camera = cam
        self.camera_ok = bool(cam is not None and cam.isOpened())
        if self.camera_ok:
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
            self._read_fail_count = 0

    def _resolve_hand_label(self, handedness_entry):
        """
        Dung ket qua handedness chinh xac cua MediaPipe + xu ly anh lat ngang (flip_mirror).
        KHONG phan biet trai/phai theo vi tri ben trai/ben phai khung hinh!
        """
        if not handedness_entry or not handedness_entry.classification:
            return None, 0.0
        cls = handedness_entry.classification[0]
        score = float(cls.score)
        if score < self.HANDEDNESS_MIN_SCORE:
            return None, score
        label = cls.label
        # Khi frame da cv2.flip(..., 1) (mirror), MediaPipe tra "Left" cho tay trai that cua nguoi choi
        need_swap = (not self.flip_mirror) ^ self.swap_handedness
        if need_swap:
            label = "Right" if label == "Left" else "Left"
        return label, score

    def _assign_left_right_hands(self, multi_lms, multi_handedness):
        """Phan tach doc lap tay trai & tay phai chi dua tren handedness + diem tin cay."""
        best_left = None
        best_right = None
        for lm, hd in zip(multi_lms, multi_handedness):
            lbl, score = self._resolve_hand_label(hd)
            if lbl == "Left":
                if best_left is None or score > best_left[0]:
                    best_left = (score, lm)
            elif lbl == "Right":
                if best_right is None or score > best_right[0]:
                    best_right = (score, lm)
        return (best_left[1] if best_left else None), (best_right[1] if best_right else None)

    def _compute_left_index_move(self, sx, sy):
        """Tinh vector di chuyen 8 huong tu dau ngon tro (LM8) voi deadzone nho & phan hoi nhanh."""
        dx = sx - 0.5
        dy = sy - 0.5
        radial = math.hypot(dx, dy)
        if radial <= self.LEFT_DEADZONE:
            return (0.0, 0.0), "TRÁI 1 NGÓN: GIỮA (DỪNG)"

        norm_mag = min(1.0, (radial - self.LEFT_DEADZONE) / max(0.05, self.LEFT_MAX_DEFLECT))
        # Tang do nhay ngay tu muc lech nho (0.48..1.0) de khong phai dua tay qua xa
        eff_mag = 0.48 + 0.52 * norm_mag
        vx = (dx / radial) * eff_mag
        vy = (dy / radial) * eff_mag
        dirs = []
        if vx < -0.22:
            dirs.append("TRÁI")
        elif vx > 0.22:
            dirs.append("PHẢI")
        if vy < -0.22:
            dirs.append("LÊN")
        elif vy > 0.22:
            dirs.append("XUỐNG")
        return (vx, vy), f"TRÁI 1 NGÓN: {'+'.join(dirs) if dirs else 'DI CHUYỂN'}"

    def _update_left_state(self, raw_gesture, index_tip_pos):
        """
        May trang thai TAY TRAI:
        - "index_move" (chi 1 ngon tro): di chuyen 8 huong + mo khoa nhat do cho lan xoe 5 ngon ke tiep.
        - "open_5" (du 5 ngon): dung di chuyen, xac nhan 3 frame lien tiep -> kich hoat NHAT 1 LAN & khoa!
        - "other" / "no_hand": dung di chuyen ngay lap tuc, mo khoa nhat do.
        Tra ve (move_vec, pickup_triggered, status_text).
        """
        self.left_gesture = raw_gesture
        if raw_gesture == "index_move" and index_tip_pos is not None:
            self._left_open5_streak = 0
            self._left_pickup_locked = False
            ix, iy = index_tip_pos
            if self.left_smooth_pos is None:
                sx, sy = ix, iy
            else:
                a = self.LEFT_SMOOTH_ALPHA
                sx = self.left_smooth_pos[0] * (1.0 - a) + ix * a
                sy = self.left_smooth_pos[1] * (1.0 - a) + iy * a
            self.left_smooth_pos = (sx, sy)
            vec, st_txt = self._compute_left_index_move(sx, sy)
            return vec, False, st_txt

        if raw_gesture == "open_5":
            self.left_smooth_pos = None
            if self._left_pickup_locked:
                return (0.0, 0.0), False, "TRÁI 5 NGÓN (HẠ TAY RỒI XÒE LẠI)"
            self._left_open5_streak += 1
            if self._left_open5_streak >= self.LEFT_OPEN5_CONFIRM_FRAMES:
                self._left_pickup_locked = True
                self._left_open5_streak = 0
                return (0.0, 0.0), True, "TRÁI 5 NGÓN – NHẶT VẬT PHẨM!"
            return (0.0, 0.0), False, "TRÁI 5 NGÓN (ĐANG XÁC NHẬN...)"

        # Tu the khac hoac mat tay trai -> dung di chuyen ngay, reset khoa nhat do
        self._left_open5_streak = 0
        self._left_pickup_locked = False
        self.left_smooth_pos = None
        if raw_gesture == "no_hand":
            return (0.0, 0.0), False, "CHƯA THẤY TAY TRÁI (WASD)"
        return (0.0, 0.0), False, "TRÁI: GIƠ 1 NGÓN ĐỂ ĐI / 5 NGÓN NHẶT"

    def _update_right_state(self, raw_gesture, finger_count):
        """
        May trang thai TAY PHAI:
        - "fire_5" (du 5 ngon): xac nhan 2 frame lien tiep -> BAN PLASMA LIEN TUC.
        - "stop" / "no_hand": ngung ban ngay lap tuc!
        """
        self.right_fingers = finger_count
        self.right_confirmed_gesture = raw_gesture
        if raw_gesture == "fire_5" and finger_count == 5:
            self._right_fire_streak += 1
            is_firing = self._right_fire_streak >= self.RIGHT_FIRE_CONFIRM_FRAMES
            self.right_firing = is_firing
            return is_firing, ("PHẢI 5 NGÓN – ĐANG BẮN PLASMA" if is_firing else "PHẢI 5 NGÓN (XÁC NHẬN...)")

        self._right_fire_streak = 0
        self.right_firing = False
        if raw_gesture == "no_hand":
            return False, "NGỪNG BẮN (CHƯA THẤY TAY PHẢI)"
        return False, f"PHẢI {finger_count}/5 NGÓN – NGỪNG BẮN"

    def toggle_object_detector(self):
        return self.object_detector.toggle()

    def set_scanner_enabled(self, flag):
        return self.object_detector.set_enabled(flag)

    def confirm_scanned_item(self, now_ms=None):
        if now_ms is None:
            now_ms = pygame.time.get_ticks()
        return self.object_detector.confirm_collect(now_ms)

    def retry_object_scan(self):
        return self.object_detector.retry_scan()

    def nhan_dien_hai_tay(self, now_ms=None):
        if now_ms is None:
            now_ms = pygame.time.get_ticks()

        result_data = {
            "left_found": False,
            "left_gesture": "no_hand",
            "left_move": (0.0, 0.0),
            "left_pickup_triggered": False,
            "left_status": "CHƯA THẤY TAY TRÁI (WASD)",
            "right_found": False,
            "right_fingers": 0,
            "right_gesture": "no_hand",
            "right_fire": False,
            "right_status": "NGỪNG BẮN (CHƯA THẤY TAY PHẢI)",
            "object_scan": self.object_detector.get_summary(now_ms),
        }

        self.left_found = False
        self.right_found = False
        self.left_move_vec = (0.0, 0.0)
        self.right_firing = False

        if not self.camera_ok or self.camera is None:
            if now_ms - self._last_reconnect_ms >= self.RECONNECT_INTERVAL_MS:
                self._last_reconnect_ms = now_ms
                self._open_camera()
            self._update_left_state("no_hand", None)
            self._update_right_state("no_hand", 0)
            self.left_status_text = "KHÔNG CÓ WEBCAM (WASD)"
            self.gesture_text = "NGỪNG BẮN (KHÔNG CÓ WEBCAM)"
            result_data["left_status"] = self.left_status_text
            result_data["right_status"] = self.gesture_text
            return result_data

        ok, frame = False, None
        try:
            ok, frame = self.camera.read()
        except Exception:
            ok = False

        if not ok or frame is None:
            self._read_fail_count += 1
            if self._read_fail_count >= 15:
                self.camera_ok = False
                self._last_reconnect_ms = now_ms
            self._update_left_state("no_hand", None)
            self._update_right_state("no_hand", 0)
            self.left_status_text = "MẤT TÍN HIỆU CAM (WASD)"
            self.gesture_text = "NGỪNG BẮN (MẤT CAM)"
            result_data["left_status"] = self.left_status_text
            result_data["right_status"] = self.gesture_text
            return result_data
        self._read_fail_count = 0

        if self.flip_mirror:
            frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        draw_bgr = frame.copy()

        # 1. AI Object Detection (chi suy luan khi che do Scanner dang mo)
        result_data["object_scan"] = self.object_detector.process_frame(rgb, draw_bgr, now_ms)

        # 2. MediaPipe Hands: phan tach tay trai & tay phai doc lap theo handedness
        mp_res = self.hands.process(rgb)
        left_lm, right_lm = None, None
        if mp_res.multi_hand_landmarks and mp_res.multi_handedness:
            left_lm, right_lm = self._assign_left_right_hands(
                mp_res.multi_hand_landmarks, mp_res.multi_handedness
            )

        # Vong deadzone nho giua khung webcam cho dau ngon tro tay trai
        fh, fw = draw_bgr.shape[:2]
        dz_r = int(self.LEFT_DEADZONE * min(fw, fh))
        cv2.circle(draw_bgr, (fw // 2, fh // 2), max(6, dz_r), (70, 210, 255), 1, cv2.LINE_AA)

        # --- TAY TRAI: 1 NGON TRO = DI CHUYEN | 5 NGON = NHAT VAT PHAM ---
        if left_lm is not None:
            self.left_found = True
            l_gest, _ = phan_loai_tay_trai(left_lm)
            tip8 = (float(left_lm.landmark[8].x), float(left_lm.landmark[8].y))
            col_l = (80, 240, 255) if l_gest == "index_move" else ((70, 225, 255) if l_gest == "open_5" else (160, 175, 200))
            ve_khung_xuong_ban_tay(draw_bgr, left_lm, color=col_l, highlight_index_tip=(l_gest == "index_move"))
            vec, pickup_trig, l_st = self._update_left_state(l_gest, tip8)
            self.left_move_vec = vec
            self.left_status_text = l_st
            result_data["left_found"] = True
            result_data["left_gesture"] = l_gest
            result_data["left_move"] = vec
            result_data["left_pickup_triggered"] = pickup_trig
            result_data["left_status"] = l_st
        else:
            _, _, l_st = self._update_left_state("no_hand", None)
            self.left_status_text = l_st
            result_data["left_status"] = l_st

        # --- TAY PHAI: DU 5 NGON = BAN PLASMA | KHONG DU 5 NGON / MAT TAY = NGUNG BAN ---
        if right_lm is not None:
            self.right_found = True
            r_gest, f_cnt = phan_loai_tay_phai(right_lm)
            is_firing, r_st = self._update_right_state(r_gest, f_cnt)
            ve_khung_xuong_ban_tay(
                draw_bgr,
                right_lm,
                color=(82, 245, 148) if is_firing else (90, 140, 235),
            )
            self.gesture_text = r_st
            result_data["right_found"] = True
            result_data["right_fingers"] = f_cnt
            result_data["right_gesture"] = r_gest
            result_data["right_fire"] = is_firing
            result_data["right_status"] = r_st
        else:
            _, r_st = self._update_right_state("no_hand", 0)
            self.gesture_text = r_st
            result_data["right_fire"] = False
            result_data["right_status"] = r_st

        rgb_draw = cv2.cvtColor(draw_bgr, cv2.COLOR_BGR2RGB)
        small = cv2.resize(rgb_draw, WEBCAM_SIZE)
        self.webcam_surface = pygame.image.frombuffer(small.tobytes(), WEBCAM_SIZE, "RGB")
        large_size = (360, 270)
        large = cv2.resize(rgb_draw, large_size)
        self.webcam_large_surface = pygame.image.frombuffer(large.tobytes(), large_size, "RGB")
        return result_data

    def close(self):
        try:
            self.object_detector.close()
        except Exception:
            pass
        try:
            self.hands.close()
        except Exception:
            pass
        if self.camera is not None:
            try:
                self.camera.release()
            except Exception:
                pass
            self.camera = None


def nhan_dien_hai_tay(hand_ctrl, now_ms=None):
    return hand_ctrl.nhan_dien_hai_tay(now_ms=now_ms)
