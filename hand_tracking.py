
import cv2
import mediapipe as mp


class HandTracker:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils

        self.hands = self.mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )

    def detect_hand(self, frame):
        # Chuyen anh BGR sang RGB
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Nhan dien ban tay
        results = self.hands.process(rgb)

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:

                # Ve cac diem tren ban tay
                self.mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS
                )

                # Lay toa do tam long ban tay
                palm = hand_landmarks.landmark[9]

                x = palm.x
                y = palm.y

                return frame, x, y, True

        return frame, 0, 0, False

    def close(self):
        self.hands.close()
