import time
import cv2


class Device:
    def __init__(self, label, pos=(0, 0)):
        self.label = label
        self.is_on = False
        self.is_highlight = False
        self.w, self.h = 200, 80
        self.x, self.y = pos

        # Thời gian bên trong và bên ngoài
        self.dwell_on_s = 0.5
        self.dwell_off_s = 1
        # State
        self._last_zone = "outside"
        self._zone_since = time.monotonic()
        self.last_toggle_time = 0

    def compute_size(self, font=cv2.FONT_HERSHEY_SIMPLEX, t_scale=0.6, thickness=1, padding_x=18, padding_y=14,
                     min_w=120, min_h=48):  # Tính w,h cho rect
        on_text = f"{self.label}: on"
        off_text = f"{self.label}: off"
        on_size = cv2.getTextSize(on_text, font, t_scale, thickness)[0]
        off_size = cv2.getTextSize(off_text, font, t_scale, thickness)[0]
        tw = max(on_size[0], off_size[0])
        th = max(on_size[1], off_size[1])
        self.w = max(min_w, tw + padding_x * 2)
        self.h = max(min_h, th + padding_y * 2)

    def is_inside_rect(self, finger_pos):  # Kiểm tra ngón trỏ có nằm trong rect hay không
        return (self.x <= finger_pos[0] <= self.w + self.x) and (self.y <= finger_pos[1] <= self.h + self.y)

    def update_highlight(self, finger_pos, now):  # Cập nhật highlight cho rect
        if now is None:
            now = time.monotonic()
        if finger_pos is None:
            inside = False
        else:
            inside = self.is_inside_rect(finger_pos)
        current_zone = "inside" if inside else "outside"

        # Nếu đổi zone (Trong hoặc ngoài) trong khoảng tg ngắn
        if current_zone != self._last_zone:
            self._last_zone = current_zone
            self._zone_since = now
            return self.is_highlight  # Chưa đủ lâu để đổi trạng thái
        # Ở cùng zone, check xem đủ lâu chưa
        elapsed = now - self._zone_since

        if current_zone == 'inside':
            if not self.is_highlight and elapsed > self.dwell_on_s:  # Nếu ko highlight và ở hơn 2s
                self.is_highlight = True
        else:
            if self.is_highlight and elapsed > self.dwell_off_s:  # Nếu highlight và ở hơn 2s
                self.is_highlight = False
        return self.is_highlight

    def update_device_state(self, category, cooldown=2):  # Cập nhật trạng thái cho rect
        if not self.is_highlight or category.category_name is None:
            return self.is_on
        # Nếu chưa đủ cooldown thì ko thay đổi trạng thái
        now = time.time()
        if now - self.last_toggle_time < cooldown:
            return self.is_on
        # Chuyền đổi trạng thái
        if category.category_name == "Open_Palm" and category.score > 0.6:
            self.is_on = True
            self.last_toggle_time = now
        if category.category_name == "Closed_Fist" and category.score > 0.7:
            self.is_on = False
            self.last_toggle_time = now
        return self.is_on
