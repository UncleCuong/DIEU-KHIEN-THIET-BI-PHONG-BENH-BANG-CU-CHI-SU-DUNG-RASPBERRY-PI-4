import cv2
import mediapipe as mp
from mediapipe.framework.formats import landmark_pb2
# ---- MediaPipe Solutions --> Drawing ----
from mediapipe import solutions as mp_solutions

import datetime


class FramePainter:
    def __init__(self, mirror=True):
        self.mirror = mirror
        self.frame = None  # BGR
        self.h = None
        self.w = None

        # Font/Style mặc định
        self.font = cv2.FONT_HERSHEY_SIMPLEX
        self.font_scale = 1
        self.thickness = 2
        self.text_color = (0, 255, 0)
        self.text_bg = (255, 255, 255)

    # ---------- Chu kỳ xử lý frame ----------
    def begin(self, frame_bgr):  # Gọi hàm này ở đầu vòng lặp, flip nếu cần và lưu width height
        if self.mirror:
            frame_bgr = cv2.flip(frame_bgr, 1)
        self.frame = frame_bgr
        self.h, self.w = frame_bgr.shape[:2]
        return self.frame

    def to_mp_image(self):  # Trả về mp.Image RGB dùng cho Mediapipe Tasks
        rgb = cv2.cvtColor(self.frame, cv2.COLOR_BGR2RGB)
        return mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

    # ---------- Các hàm để vẽ lên frame ----------
    @staticmethod
    def _to_landmarks_list(lmks):
        lmlist = landmark_pb2.NormalizedLandmarkList()
        for l in lmks:
            lmlist.landmark.add(x=l.x, y=l.y, z=getattr(l, 'z', 0.0))
        return lmlist

    def draw_landmarks(self, lmks):  # Vẽ 21 chấm trên bàn tay
        lmlist = self._to_landmarks_list(lmks)
        mp_solutions.drawing_utils.draw_landmarks(
            self.frame,
            lmlist,
            mp_solutions.hands.HAND_CONNECTIONS,
            mp_solutions.drawing_styles.get_default_hand_landmarks_style(),
            mp_solutions.drawing_styles.get_default_hand_connections_style())

    def draw_pointer(self, lmks):  # Vẽ chấm ngón trỏ của bàn tay
        x = int(lmks[8].x * self.w)
        y = int(lmks[8].y * self.h)
        cv2.circle(self.frame, (x, y), 8, (255, 255, 0), -1)

    def draw_label(self, text, org=(10, 40), scale=1):  # Vẽ label của cử chỉ
        cv2.putText(self.frame, text, org, self.font, scale, self.text_color, self.thickness, cv2.LINE_AA)

    def draw_rectangle(self, text, w, h, is_active, is_highlight, pos):  # Vẽ Icon của thiết bị
        img = self.frame
        x, y = pos

        # Xữ lý text hiển thị
        display_text = f"{text}: {'on' if is_active else 'off'}"
        # Màu sắc theo trạng thái is_active
        rect_color = (0, 255, 0) if is_active else (150, 150, 150)
        text_color = (0, 0, 0)
        highlight_color = (0, 200, 255)
        # Hiệu ứng highlight khi được chọn
        if is_highlight:
            overlay = img.copy()
            cv2.rectangle(overlay, (x, y), (x + w, y + h), highlight_color, -1, cv2.LINE_AA)
            img[:] = cv2.addWeighted(overlay, 0.3, img, 0.7, 0)
            thickness = 3
        else:
            radius = 0
            thickness = 2
        # Vẽ khung rectangle
        cv2.rectangle(img, (x, y), (x + w, y + h), rect_color, thickness, cv2.LINE_AA)
        # Căn giữa cho text
        t_scale = 0.6
        t_size = cv2.getTextSize(display_text, self.font, t_scale, 1)[0]
        text_x = x + (w - t_size[0]) // 2
        text_y = y + (h + t_size[1]) // 2
        cv2.putText(img, display_text, (text_x, text_y), self.font, t_scale, text_color, 2, cv2.LINE_AA)
        # Cập nhật lại frame
        self.frame = img
        return self.frame

    # ---------- Các hàm khác ----------
    def get_finger_pos(self, lmks):  # Lấy tọa độ của ngón trỏ
        return int(lmks[8].x * self.w), int(lmks[8].y * self.h)

    @staticmethod
    def get_datetime_label():
        now = datetime.datetime.now()
        # Map các thứ trong tuần
        weekdays = {
            0: "Monday",
            1: "Tuesday",
            2: "Wednesday",
            3: "Thursday",
            4: "Friday",
            5: "Saturday",
            6: "Sunday"
        }

        thu = weekdays[now.weekday()]
        date_str = now.strftime("%d/%m/%Y")
        time_str = now.strftime("%H:%M:%S")

        return f"{thu} - {date_str} - {time_str}"
