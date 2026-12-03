from collections import deque
import math
import cv2
import mediapipe as mp
import pygame

from game.config import WEBCAM_SIZE


# Ten hien thi cua cac cu chi tay phai (7 ky nang)
SKILL_GESTURE_LABELS = {
    "none": "KHÔNG CÓ",
    "laser": "XÒE 5 NGÓN (LASER KÉP)",
    "shield": "NẮM TAY (KHIÊN)",
    "missile": "CHỤM NGÓN (TÊN LỬA)",
    "lightning": "3 NGÓN (SÉT)",
    "space_bomb": "4 NGÓN (BOM)",
    "teleport": "VUỐT (DỊCH CHUYỂN)",
}


def _dist2d(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def dem_ngon_tay_trai(landmarks):
    """
    Dem chinh xac 1, 2 hoac 3 ngon (tro, giua, ap ut) tren BAN TAY TRAI de chon nang cap:
    - Chi tinh ngon tro (8), ngon giua (12) va ngon ap ut (16).
    - Khong tinh ngon cai (4); ngon ut (20) PHAI gap xuong de tranh nham 4-5 ngon thanh 3 ngon.
    - Ket hop chieu cao khop va khoang cach tu co tay de chong nham giua 1, 2 va 3 ngon.
    Tra ve 1, 2, 3 neu hop le; tra ve 0 neu 0 ngon, 4-5 ngon hoac khong ro rang.
    """
    lm = landmarks.landmark
    wrist = lm[0]
    palm_size = max(0.05, _dist2d(wrist, lm[9]))
    up_margin = palm_size * 0.14
    down_margin = palm_size * 0.04

    def is_up(tip, pip):
        return (lm[tip].y < lm[pip].y - up_margin) and (
            _dist2d(lm[tip], wrist) > _dist2d(lm[pip], wrist) * 1.08
        )

    def is_down(tip, pip):
        return (lm[tip].y > lm[pip].y + down_margin) or (
            _dist2d(lm[tip], wrist) < _dist2d(lm[pip], wrist) * 1.02
        )

    index_up = is_up(8, 6)
    middle_up = is_up(12, 10)
    ring_up = is_up(16, 14)

    middle_down = is_down(12, 10)
    ring_down = is_down(16, 14)
    pinky_down = is_down(20, 18)

    # Neu ngon ut dang gio (4 hoac 5 ngon) -> khong chon the nao
    if not pinky_down:
        return 0

    if index_up and middle_down and ring_down:
        return 1
    if index_up and middle_up and ring_down:
        return 2
    if index_up and middle_up and ring_up:
        return 3
    return 0


def nhan_dien_ky_nang(landmarks):
    """
    Phan loai cu chi ky nang tinh tu 21 diem moc cua TAY PHAI.
    Chong nham lan chat che giua cac cu chi:
    - Nam tay (shield) kiem tra truoc chum ngon (missile).
    - 3 ngon (lightning) tach biet voi 4 ngon (space_bomb) bang ngon ut.
    - 4 ngon (space_bomb: ngon cai gap vao long ban tay) tach biet voi
      xoe 5 ngon (laser: ngon cai xoe rong ra ngoai).
    Tra ve: 'laser', 'shield', 'missile', 'lightning', 'space_bomb', hoac 'none'.
    """
    lm = landmarks.landmark
    wrist = lm[0]
    palm_size = max(0.05, _dist2d(wrist, lm[9]))
    palm_width = max(0.04, _dist2d(lm[5], lm[17]))

    up_margin = palm_size * 0.12
    down_margin = palm_size * 0.04

    index_up = lm[8].y < (lm[6].y - up_margin)
    middle_up = lm[12].y < (lm[10].y - up_margin)
    ring_up = lm[16].y < (lm[14].y - up_margin)
    pinky_up = lm[20].y < (lm[18].y - up_margin)

    index_down = lm[8].y > (lm[6].y - down_margin)
    middle_down = lm[12].y > (lm[10].y + down_margin)
    ring_down = lm[16].y > (lm[14].y + down_margin)
    pinky_down = lm[20].y > (lm[18].y + down_margin)

    # 1. NAM TAY PHAI -> Khien nang luong (kiem tra truoc chum ngon de khong bi nham)
    is_fist = index_down and middle_down and ring_down and pinky_down and (
        not index_up and not middle_up and not ring_up and not pinky_up
    )
    if is_fist:
        return "shield"

    # 2. CHUM NGON CAI VA NGON TRO -> Ten lua truy duoi (cac ngon khac khong nam chat)
    pinch_ratio = _dist2d(lm[4], lm[8]) / palm_size
    other_fingers_open = middle_up or ring_up or pinky_up
    if pinch_ratio < 0.42 and other_fingers_open:
        return "missile"

    # 3. GIO 3 NGON TAY (tro + giua + ap ut gio len, ngon ut gap xuong) -> Set nang luong
    if index_up and middle_up and ring_up and pinky_down:
        return "lightning"

    # 4 & 5. Ca 4 ngon tro/giua/ap ut/ut deu gio len: phan biet 4 NGON vs XOE 5 NGON bang ngon cai
    if index_up and middle_up and ring_up and pinky_up and pinch_ratio >= 0.42:
        # Ngon cai xoe rong khi dau ngon cai (4) xa goc ngon ut (17) va xa goc ngon tro (5)
        thumb_to_pinky = _dist2d(lm[4], lm[17]) / palm_width
        thumb_to_index = _dist2d(lm[4], lm[5]) / palm_width
        thumb_open = (thumb_to_pinky >= 1.18) and (thumb_to_index >= 0.50)
        if thumb_open:
            return "laser"
        return "space_bomb"

    return "none"


class HandController:
    """
    Quan ly webcam va MediaPipe Hands nhan dien dong thoi 2 ban tay:
    - TAY TRAI (Left): uu tien dieu khien vi tri may bay (khung xuong xanh duong).
    - TAY PHAI (Right): nhan dien cu chi kich hoat 7 ky nang chien dau (khung xuong do).
    """

    HANDEDNESS_MIN_SCORE = 0.70
    DEBOUNCE_FRAMES = 3
    RETRIGGER_COOLDOWN_MS = 350
    LEVEL_UP_HOLD_MS = 600  # Giu dung so ngon tay trai it nhat 0.6 giay de xac nhan
    SWIPE_WINDOW_MS = 220
    SWIPE_MIN_DX = 0.14
    SWIPE_COOLDOWN_MS = 650

    def __init__(self, camera_index=0, flip_mirror=True, swap_handedness=False):
        self.camera = cv2.VideoCapture(camera_index)
        self.camera_ok = self.camera.isOpened()
        if self.camera_ok:
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)

        self.flip_mirror = flip_mirror
        self.swap_handedness = swap_handedness

        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            max_num_hands=2,
            model_complexity=0,
            min_detection_confidence=0.65,
            min_tracking_confidence=0.65,
        )

        # Mau ve khung xuong (BGR)
        self.left_point_spec = self.mp_draw.DrawingSpec(
            color=(255, 180, 40), thickness=2, circle_radius=3
        )
        self.left_line_spec = self.mp_draw.DrawingSpec(
            color=(255, 110, 0), thickness=2, circle_radius=2
        )
        self.right_point_spec = self.mp_draw.DrawingSpec(
            color=(90, 90, 255), thickness=2, circle_radius=3
        )
        self.right_line_spec = self.mp_draw.DrawingSpec(
            color=(40, 40, 255), thickness=2, circle_radius=2
        )

        # Trang thai TAY TRAI (di chuyen trong PLAYING + chon the 1/2/3 trong LEVEL_UP)
        self.left_found = False
        self.left_x = None
        self.left_y = None
        self.smooth_left_x = None
        self.smooth_left_y = None
        self.left_last_seen_ms = 0
        self.left_fingers = 0
        self.left_hold_ms = 0
        self.left_hold_progress = 0.0
        self.left_level_locked = False
        self._left_hold_target = 0
        self._left_hold_start_ms = 0

        # Trang thai TAY PHAI (ky nang, vuot dich chuyen, giu Ultimate)
        self.right_found = False
        self.right_raw_gesture = "none"
        self.right_confirmed_gesture = "none"
        self._gesture_streak_name = "none"
        self._gesture_streak_count = 0
        self._last_triggered_gesture = "none"
        self._last_trigger_time_ms = 0

        self._right_history = deque(maxlen=12)
        self._last_swipe_time_ms = 0
        self._prev_right_pos = None

        self.gesture_text = "Chưa thấy tay phải"
        self.left_status_text = "Không thấy"
        self.webcam_surface = None

    def _resolve_hand_label(self, handedness_entry):
        """Xac dinh chinh xac nhan 'Left' / 'Right' voi anh lat guong va nguong tin cay."""
        if not handedness_entry or not handedness_entry.classification:
            return None, 0.0
        cls = handedness_entry.classification[0]
        score = float(cls.score)
        if score < self.HANDEDNESS_MIN_SCORE:
            return None, score

        label = cls.label
        need_swap = (not self.flip_mirror) ^ self.swap_handedness
        if need_swap:
            label = "Right" if label == "Left" else "Left"
        return label, score

    def _detect_right_swipe(self, palm_x, palm_y, now_ms):
        """
        Phat hien vuot nhanh ban tay phai sang trai (-1) hoac sang phai (+1) de Dich chuyen.
        Tra ve -1, +1, hoac 0 neu khong vuot.
        """
        self._right_history.append((now_ms, palm_x, palm_y))
        while self._right_history and (now_ms - self._right_history[0][0]) > self.SWIPE_WINDOW_MS:
            self._right_history.popleft()

        if (now_ms - self._last_swipe_time_ms) < self.SWIPE_COOLDOWN_MS:
            return 0
        if len(self._right_history) < 3:
            return 0

        old_t, old_x, old_y = self._right_history[0]
        dx = palm_x - old_x
        dy = palm_y - old_y
        if abs(dx) >= self.SWIPE_MIN_DX and abs(dx) > abs(dy) * 1.6:
            self._last_swipe_time_ms = now_ms
            self._right_history.clear()
            return 1 if dx > 0 else -1
        return 0

    def _update_right_gesture_debounce(self, raw_gesture, now_ms):
        """
        Loc nhieu & chong kich hoat lap lai:
        - 'laser' cho phep ban lien tuc (hoi chieu 0.3s) khi giu xoe 5 ngon.
        - 'shield', 'missile', 'lightning', 'space_bomb' chi kich hoat 1 lan moi cu chi.
        """
        self.right_raw_gesture = raw_gesture

        if raw_gesture == "none":
            self._gesture_streak_name = "none"
            self._gesture_streak_count = 0
            self.right_confirmed_gesture = "none"
            self._last_triggered_gesture = "none"
            return {"laser_active": False, "triggered_skill": None}

        if raw_gesture == self._gesture_streak_name:
            self._gesture_streak_count += 1
        else:
            self._gesture_streak_name = raw_gesture
            self._gesture_streak_count = 1

        needed = 2 if raw_gesture == "laser" else self.DEBOUNCE_FRAMES
        if self._gesture_streak_count < needed:
            return {
                "laser_active": self.right_confirmed_gesture == "laser",
                "triggered_skill": None,
            }

        self.right_confirmed_gesture = raw_gesture

        if raw_gesture == "laser":
            self._last_triggered_gesture = "laser"
            return {"laser_active": True, "triggered_skill": None}

        triggered = None
        if (
            raw_gesture != self._last_triggered_gesture
            and (now_ms - self._last_trigger_time_ms) >= self.RETRIGGER_COOLDOWN_MS
        ):
            triggered = raw_gesture
            self._last_triggered_gesture = raw_gesture
            self._last_trigger_time_ms = now_ms

        return {"laser_active": False, "triggered_skill": triggered}

    def reset_level_up_hold(self, lock=False):
        """Huy thanh tien trinh xac nhan Level Up (va khoa chong chon lap neu lock=True)."""
        self.left_fingers = 0
        self.left_hold_ms = 0
        self.left_hold_progress = 0.0
        self._left_hold_target = 0
        self._left_hold_start_ms = 0
        if lock:
            self.left_level_locked = True

    def _update_left_level_up_choice(self, left_found, fingers, now_ms):
        """
        Xu ly giu 1, 2 hoac 3 ngon tay trai trong 0.6 giay de chon nang cap:
        - Mat tay hoac doi so ngon -> huy thanh tien trinh ngay lap tuc.
        - Du 0.6s -> tra ve lua chon 1 lan duy nhat va khoa cho den khi ha tay.
        """
        if not left_found or fingers not in (1, 2, 3):
            self.left_fingers = 0
            self.left_hold_ms = 0
            self.left_hold_progress = 0.0
            self._left_hold_target = 0
            self._left_hold_start_ms = 0
            # Khi ha tay hoac khong co cu chi hop le -> mo khoa cho luot chon tiep theo
            self.left_level_locked = False
            return 0

        self.left_fingers = fingers
        if self.left_level_locked:
            self.left_hold_ms = 0
            self.left_hold_progress = 0.0
            return 0

        if fingers != self._left_hold_target:
            self._left_hold_target = fingers
            self._left_hold_start_ms = now_ms
            self.left_hold_ms = 0
            self.left_hold_progress = 0.0
            return 0

        self.left_hold_ms = max(0, now_ms - self._left_hold_start_ms)
        self.left_hold_progress = min(1.0, self.left_hold_ms / float(self.LEVEL_UP_HOLD_MS))

        if self.left_hold_ms >= self.LEVEL_UP_HOLD_MS:
            confirmed = fingers
            self.reset_level_up_hold(lock=True)
            return confirmed

        return 0

    def nhan_dien_hai_tay(self, now_ms=None, level_up_mode=False):
        """
        Doc webcam, phan tach tay trai/phai, ve xuong xanh/do va tra ve du lieu hai tay.
        - PLAYING (level_up_mode=False): tay trai dieu khien phi thuyen, tay phai kich hoat ky nang.
        - LEVEL_UP (level_up_mode=True): chi dung tay trai gio 1/2/3 ngon (giu 0.6s), bo qua tay phai.
        """
        if now_ms is None:
            now_ms = pygame.time.get_ticks()

        self.left_found = False
        self.right_found = False

        result_data = {
            "left_found": False,
            "left_pos": None,
            "left_fingers": 0,
            "left_hold_ms": 0,
            "left_hold_progress": 0.0,
            "left_level_choice": 0,
            "left_locked": self.left_level_locked,
            "right_found": False,
            "right_steady": False,
            "right_gesture": "none",
            "laser_active": False,
            "triggered_skill": None,
            "teleport_dir": 0,
        }

        if not self.camera_ok:
            self.webcam_surface = None
            self.left_status_text = "Không có webcam"
            self.gesture_text = "Dùng bàn phím"
            if level_up_mode:
                self._update_left_level_up_choice(False, 0, now_ms)
            return result_data

        ret, frame = self.camera.read()
        if not ret:
            return result_data

        if self.flip_mirror:
            frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_result = self.hands.process(rgb)

        fh, fw = frame.shape[:2]
        best_left = None
        best_right = None

        if mp_result.multi_hand_landmarks and mp_result.multi_handedness:
            for hand_lms, handedness in zip(
                mp_result.multi_hand_landmarks, mp_result.multi_handedness
            ):
                label, score = self._resolve_hand_label(handedness)
                if label == "Left":
                    if best_left is None or score > best_left[0]:
                        best_left = (score, hand_lms)
                elif label == "Right":
                    if best_right is None or score > best_right[0]:
                        best_right = (score, hand_lms)

        # ---- TAY TRAI: DI CHUYEN (PLAYING) HOAC CHON NANG CAP 1/2/3 NGON (LEVEL_UP) ----
        if best_left is not None:
            _, left_lms = best_left
            palm = left_lms.landmark[9]
            raw_x, raw_y = float(palm.x), float(palm.y)

            self.left_found = True
            self.left_last_seen_ms = now_ms
            result_data["left_found"] = True

            if level_up_mode:
                fingers = dem_ngon_tay_trai(left_lms)
                confirmed = self._update_left_level_up_choice(True, fingers, now_ms)
                result_data["left_fingers"] = self.left_fingers
                result_data["left_hold_ms"] = self.left_hold_ms
                result_data["left_hold_progress"] = self.left_hold_progress
                result_data["left_level_choice"] = confirmed
                result_data["left_locked"] = self.left_level_locked
                self.left_status_text = f"LEFT HAND: {fingers} NGÓN" if fingers else "LEFT HAND: 0 NGÓN"
            else:
                # Khong o man hinh Level Up -> dam bao trang thai giu Level Up sach se
                self.reset_level_up_hold(lock=False)
                self.left_level_locked = False
                if self.smooth_left_x is None:
                    self.smooth_left_x, self.smooth_left_y = raw_x, raw_y
                elif math.hypot(raw_x - self.smooth_left_x, raw_y - self.smooth_left_y) > 0.008:
                    self.smooth_left_x += (raw_x - self.smooth_left_x) * 0.38
                    self.smooth_left_y += (raw_y - self.smooth_left_y) * 0.38

                self.left_x = self.smooth_left_x
                self.left_y = self.smooth_left_y
                self.left_status_text = "LEFT HAND: OK"
                result_data["left_pos"] = (self.left_x, self.left_y)

            self.mp_draw.draw_landmarks(
                frame,
                left_lms,
                self.mp_hands.HAND_CONNECTIONS,
                self.left_point_spec,
                self.left_line_spec,
            )
            lx = max(4, min(fw - 110, int(palm.x * fw) - 38))
            ly = max(16, int(min(p.y for p in left_lms.landmark) * fh) - 8)
            tag = f"LEFT ({self.left_fingers})" if (level_up_mode and self.left_fingers) else "LEFT HAND"
            cv2.putText(
                frame,
                tag,
                (lx, ly),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                (255, 190, 60),
                1,
                cv2.LINE_AA,
            )
        else:
            if level_up_mode:
                self._update_left_level_up_choice(False, 0, now_ms)
                result_data["left_locked"] = self.left_level_locked
            else:
                if now_ms - self.left_last_seen_ms > 1200:
                    self.smooth_left_x = None
                    self.smooth_left_y = None
            self.left_status_text = "Không thấy tay trái"

        # ---- TAY PHAI: CHI HOAT DONG KHI PLAYING (KHONG KICH HOAT KY NANG TRONG LEVEL_UP) ----
        if level_up_mode:
            self._right_history.clear()
            self._prev_right_pos = None
            self._update_right_gesture_debounce("none", now_ms)
            self.gesture_text = "Đang chọn nâng cấp"
        elif best_right is not None:
            _, right_lms = best_right
            self.right_found = True
            rpalm = right_lms.landmark[9]
            rx_norm, ry_norm = float(rpalm.x), float(rpalm.y)

            if self._prev_right_pos is not None:
                move_delta = math.hypot(
                    rx_norm - self._prev_right_pos[0], ry_norm - self._prev_right_pos[1]
                )
                result_data["right_steady"] = move_delta < 0.045
            else:
                result_data["right_steady"] = True
            self._prev_right_pos = (rx_norm, ry_norm)

            swipe_dir = self._detect_right_swipe(rx_norm, ry_norm, now_ms)
            if swipe_dir != 0:
                result_data["right_found"] = True
                result_data["right_steady"] = False
                result_data["right_gesture"] = "teleport"
                result_data["triggered_skill"] = "teleport"
                result_data["teleport_dir"] = swipe_dir
                self.right_confirmed_gesture = "teleport"
                self.gesture_text = SKILL_GESTURE_LABELS["teleport"]
            else:
                raw_skill = nhan_dien_ky_nang(right_lms)
                debounce_res = self._update_right_gesture_debounce(raw_skill, now_ms)

                result_data["right_found"] = True
                result_data["right_gesture"] = self.right_confirmed_gesture
                result_data["laser_active"] = debounce_res["laser_active"]
                result_data["triggered_skill"] = debounce_res["triggered_skill"]
                self.gesture_text = SKILL_GESTURE_LABELS.get(
                    self.right_confirmed_gesture, "KHÔNG CÓ"
                )

            self.mp_draw.draw_landmarks(
                frame,
                right_lms,
                self.mp_hands.HAND_CONNECTIONS,
                self.right_point_spec,
                self.right_line_spec,
            )
            rx = max(4, min(fw - 102, int(rpalm.x * fw) - 38))
            ry = max(16, int(min(p.y for p in right_lms.landmark) * fh) - 8)
            cv2.putText(
                frame,
                "RIGHT HAND",
                (rx, ry),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                (80, 90, 255),
                1,
                cv2.LINE_AA,
            )
        else:
            self._right_history.clear()
            self._prev_right_pos = None
            self._update_right_gesture_debounce("none", now_ms)
            self.gesture_text = "Không thấy tay phải"

        preview = cv2.resize(frame, WEBCAM_SIZE)
        preview = cv2.cvtColor(preview, cv2.COLOR_BGR2RGB)
        self.webcam_surface = pygame.surfarray.make_surface(preview.swapaxes(0, 1))

        return result_data

    def close(self):
        """Giai phong webcam va tai nguyen MediaPipe."""
        if self.camera.isOpened():
            self.camera.release()
        self.hands.close()
        cv2.destroyAllWindows()


def nhan_dien_hai_tay(hand_ctrl, now_ms=None, level_up_mode=False):
    """Ham tien ich goi nhan dien 2 ban tay tu HandController."""
    return hand_ctrl.nhan_dien_hai_tay(now_ms, level_up_mode=level_up_mode)
