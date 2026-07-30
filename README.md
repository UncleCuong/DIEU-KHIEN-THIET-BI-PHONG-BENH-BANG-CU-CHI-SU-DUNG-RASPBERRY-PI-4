# 🏥 ĐIỀU KHIỂN THIẾT BỊ PHÒNG BỆNH BẰNG CỬ CHỈ SỬ DỤNG RASPBERRY PI 4

> **Môn học:** Đồ án 2  
> **Nền tảng:** Raspberry Pi 4 & ESP32  
> **Lĩnh vực:** IoT / AI / Xử lý ảnh

---

## 📝 Giới Thiệu Dự Án

Hệ thống **Điều khiển thiết bị phòng bệnh bằng cử chỉ** được thiết kế nhằm hỗ trợ bệnh nhân có thể dễ dàng điều khiển các thiết bị cơ bản trong phòng bệnh như **Đèn** và **Quạt** thông qua cử chỉ tay.

Sử dụng **Raspberry Pi 4** kết hợp **Pi Camera** để xử lý hình ảnh nhận diện cử chỉ, sau đó truyền tín hiệu điều khiển tới **ESP32** để kích hoạt các thiết bị phần cứng. Đồng thời, hệ thống tích hợp **Màn hình LCD** hiển thị phản hồi trực quan và **Web Server nội bộ** giúp y bác sĩ/người nhà dễ dàng theo dõi và quản lý trạng thái thiết bị theo thời gian thực.

---

## ✨ Tính Năng Chính

- 🖐 **Nhận diện cử chỉ tay (Gesture Recognition):** Phân tích hình ảnh từ Pi Camera theo thời gian thực để nhận diện các cử chỉ điều khiển.
- ⚡ **Điều khiển thiết bị tự động:** Bật/Tắt Đèn và Quạt dựa trên cử chỉ tương ứng.
- 🖥 **Hiển thị trực quan (LCD Display):** Hiển thị cử chỉ vừa nhận diện và trạng thái hiện tại của thiết bị ngay tại phòng bệnh.
- 🌐 **Web Management Nội Bộ:** Giao diện Web giúp theo dõi trạng thái Bật/Tắt và có thể điều khiển trực tiếp các thiết bị từ xa qua mạng LAN.
- 🔗 **Giao tiếp phần cứng ổn định:** Kết nối giữa Raspberry Pi 4 (Xử lý AI/Web) và ESP32 (Mạch điều khiển tải/thiết bị).

---

## 🛠 Phần Cứng

- **Bo mạch xử lý trung tâm:** Raspberry Pi 4 Model B
- **Bo mạch điều khiển thiết bị:** ESP32
- **Camera:** Raspberry Pi Camera Module
- **Thiết bị hiển thị:** Màn hình LCD (I2C)
- **Thiết bị điều khiển:** Đèn, Quạt (kết nối qua Module Relay)
