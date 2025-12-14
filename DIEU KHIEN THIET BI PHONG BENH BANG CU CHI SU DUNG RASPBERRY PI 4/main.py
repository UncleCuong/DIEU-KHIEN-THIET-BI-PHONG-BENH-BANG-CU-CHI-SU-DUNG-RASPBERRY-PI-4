import cv2
from picamera2 import Picamera2
import time
from pathlib import Path
import mediapipe as mp
# ---- MediaPipe Tasks (Gesture Recognizer) ----
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# ---- Các module khác ----
from frame_painter import FramePainter
from devices import Device
from mqtt_manager import MQTTManager

# ---- Model ----
MODEL_PATH = Path(r'model/gesture_recognizer.task')


def layout_center_row(devices, frame_w, center_y, gap=24, left_margin=10):  # Layout cho đẹp
    total_w = sum(d.w for d in devices) + gap * (len(devices) - 1 if len(devices) > 1 else 0)
    start_x = max((frame_w - total_w) // 2, left_margin)
    y = max(0, center_y - max(d.h for d in devices) // 2)
    x = start_x
    for d in devices:
        d.x = x
        d.y = y
        x += d.w + gap


def layout_center_grid(devices, frame_w, frame_h, gap_x=26, gap_y=30, max_per_row=4, top_margin_ratio=0.28):
    rows = [devices[i:i + max_per_row] for i in range(0, len(devices), max_per_row)]
    total_h = sum(max(d.h for d in row) for row in rows) + gap_y * (len(rows) - 1)
    start_y = int(frame_h * top_margin_ratio)

    y = start_y
    for row in rows:
        total_w = sum(d.w for d in row) + gap_x * (len(row) - 1)
        start_x = (frame_w - total_w) // 2
        x = start_x
        for d in row:
            d.x = x
            d.y = y
            x += d.w + gap_x
        y += max(d.h for d in row) + gap_y

def layout_center_table(devices, frame_w, frame_h, max_per_row=4, max_per_col=2, gap_x=26, gap_y=30):
    # Tổng số device cần bố trí
    total_dev = len(devices)

    # Số hàng thực tế (không vượt quá max_per_col)
    num_rows = min(max_per_col, (total_dev + max_per_row - 1) // max_per_row)

    # Tạo grid rỗng
    grid = [[] for _ in range(num_rows)]

    # Nhét thiết bị vào từng hàng
    idx = 0
    for r in range(num_rows):
        for c in range(max_per_row):
            if idx < total_dev:
                grid[r].append(devices[idx])
                idx += 1

    # Tính chiều cao tổng của grid
    rows_h = [
        max(d.h for d in row) if len(row) else 0
        for row in grid]

    total_h = sum(rows_h) + gap_y * (num_rows - 1)

    # Bắt đầu Y để grid được căn giữa theo chiều dọc
    start_y = (frame_h - total_h) // 2
    y = start_y

    # Bố trí từng hàng
    for row_i, row in enumerate(grid):
        if not row:
            continue

        # Chiều rộng hàng
        row_w = sum(d.w for d in row) + gap_x * (len(row) - 1)

        # Bắt đầu X để căn giữa theo chiều ngang
        x = (frame_w - row_w) // 2

        # Chiều cao hàng
        row_h = rows_h[row_i]

        # Gán vị trí cho từng device
        for d in row:
            d.x = x
            d.y = y
            x += d.w + gap_x

        # Sang hàng kế
        y += row_h + gap_y
        
def main():
    base_options = python.BaseOptions(model_asset_path=MODEL_PATH) if MODEL_PATH else python.BaseOptions()
    options = vision.GestureRecognizerOptions(
        base_options=base_options,
        running_mode=vision.RunningMode.VIDEO)
    recognizer = vision.GestureRecognizer.create_from_options(options)

    t0 = time.perf_counter()
    # ---- Khởi tạo FramePainter ----
    painter = FramePainter(mirror=True)

    # ---- Khởi tạo các Device ----
    devices_name = ["Lamp1", "Lamp2", "Fan1", "Fan2"]  # Tối đa 5 thiết bị
    devices = [Device(name) for name in devices_name]
    did_layout = False

    # ---- Khởi tạo MQTT ----
    mqtt = MQTTManager(host='localhost', port=1883, client_id='gesture_ui_pc')
    BASE_TOPIC = "room"
    device_topics = [f"{BASE_TOPIC}/{d.label.lower()}/control" for d in devices]

    # Đọc retained message 1 lần
    retained = mqtt.read_retained(device_topics, timeout=1.5)
    for d in devices:
        topic = f"{BASE_TOPIC}/{d.label.lower()}/control"
        if topic in retained:
            val = retained[topic].upper()
            if val in ("ON", "OFF"):
                d.is_on = (val == "ON")
                print(f"[BOOT] {d.label} = {val}")

    # Theo dõi trạng thái lần trước để chỉ publish khi đổi
    last_states = {d.label: d.is_on for d in devices}

    # ---- Camera ----
    picam2 = Picamera2()

    picam_config = picam2.create_preview_configuration(
        main={"size": (640, 480), "format": "RGB888"}
    )
    picam2.configure(picam_config)
    picam2.start()
    
    # cap = cv2.VideoCapture(0)
    # cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    # cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    # if not cap.isOpened():
        # print("Cannot open camera")
        # return

    while True:
        # ---- Đọc frame từ camera ----
        # ret, frame_bgr = cap.read()
        frame_bgr = picam2.capture_array()
        # frame_bgr = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2BGR)
        # if not ret:
            # break
        # # ---- Kiểm tra xem có được resize chưa ----
        # h, w = frame_bgr.shape[:2]
        # if (w, h) != (640, 480):
            # frame_bgr = cv2.resize(frame_bgr, (640, 480))

        # ---- Bắt đầu xử lý Frame, Tạo mp.Image() và timestamp----
        frame_bgr = painter.begin(frame_bgr)
        mp_image = painter.to_mp_image()
        timestamp_ms = int((time.perf_counter() - t0) * 1000)
        now = time.monotonic()

        # ---- layout 1 lần các device -----
        if not did_layout:
            for d in devices:
                d.compute_size(painter.font, t_scale=0.6, thickness=1)
            # layout_center_row(devices, frame_w=painter.w, center_y=int(painter.h * 0.18), gap=26)
            layout_center_grid(devices, frame_w=painter.w, frame_h=painter.h, max_per_row=4)
            # layout_center_table(devices, frame_w=painter.w, frame_h=painter.h, max_per_row=2, max_per_col=2,
                                # gap_x=50, gap_y=50)
            did_layout = True

        # ---- Nhận dạng cử chỉ từ video ----
        result = recognizer.recognize_for_video(mp_image, timestamp_ms)

        hand = None
        cat = None
        if result:
            hand = result.hand_landmarks[0] if result.hand_landmarks and len(result.hand_landmarks[0]) > 0 else None
            cat = result.gestures[0][0] if result.gestures and len(result.gestures[0]) > 0 else None
            # ---- Vẽ Landmarks của bàn tay----
            if hand:
                # painter.draw_landmarks(hand)  # Vẽ 21 điểm của bàn tay
                painter.draw_pointer(hand)  # Vẽ pointer của ngón trỏ

        # ---- Cập nhật highlight cho tất cả device ----
        if cat is not None and cat.category_name == "Pointing_Up":
            finger = painter.get_finger_pos(hand) if hand is not None else None
            for d in devices:
                d.update_highlight(finger, now)
        else:
            for d in devices:
                d.update_highlight(None, now)

        # # Vẽ label cử chỉ bàn tay
        if cat is not None:
            painter.draw_label(f"{cat.category_name} ({cat.score:.2f})", org=(10, 70), scale = 0.7)
        # Vẽ label thông tin thời gian
        datetime_label = painter.get_datetime_label()
        painter.draw_label(datetime_label, org=(10, 40), scale=0.7)
        # Cập nhật trạng thái của tất cả device
        if cat is not None:
            for d in devices:
                d.update_device_state(cat)

        # ---- PUBLISH MQTT KHI THAY ĐỔI ----
        for d in devices:
            if d.is_on != last_states[d.label]:
                mqtt.publish_device_state(BASE_TOPIC, d.label, d.is_on)
                last_states[d.label] = d.is_on

        # Vẽ các Icon device
        for d in devices:
            painter.draw_rectangle(d.label, d.w, d.h, d.is_on, d.is_highlight, (d.x, d.y))

        # ---- Hiễn thị ra cửa sổ ----
        # frame_bgr = cv2.cvtColor(frame_bgr, cv2.COLOR_RGB2BGR)
        cv2.imshow('Gesture_Recognizer', frame_bgr)

        # ---- Thoát ra ----
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    # cap.release()
    picam2.stop()
    cv2.destroyAllWindows()
    recognizer.close()
    mqtt.close()


if __name__ == '__main__':
    main()
