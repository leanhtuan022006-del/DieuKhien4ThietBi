# Ứng dụng điều khiển ON/OFF 4 thiết bị (Python + PyQt5)

Chương trình desktop viết bằng Python và PyQt5 cho phép bật/tắt độc lập 4 thiết bị trên cùng một cửa sổ. Giao diện hiển thị đồng thời ảnh thiết bị, đèn báo trạng thái, nhãn ON/OFF, số thiết bị đang bật và thao tác vừa thực hiện.

## Môi trường chạy thử

- Windows (PowerShell 5.1)
- Python 3.12.8
- PyQt5 5.15.11 (`PyQt5-sip==12.17.2`, `PyQt5-Qt5==5.15.2`, Qt 5.15.2)

Lưu ý: khi thử nghiệm trên máy có Python 3.15.2 hoặc cài bản `PyQt5==5.15.12` + `PyQt5-sip==12.20.2`, tiến trình bị thoát đột ngột (`0xC0000005` ở `VCRUNTIME140.dll`) ngay lúc tạo `QApplication`. Vì vậy `requirements.txt` đã cố định bản `PyQt5==5.15.11` và khuyến nghị tạo môi trường bằng Python 3.12.

## Cấu trúc thư mục

- `main.py`: khởi tạo cửa sổ `MainWindow`, nạp giao diện `.ui`, nạp sẵn 8 ảnh thiết bị và gắn sự kiện cho 8 nút.
- `controller.py`: lưu trạng thái 4 thiết bị bằng danh sách Boolean (`[False, False, False, False]`) và danh sách tên thiết bị `DEVICES`.
- `ui/main_window.ui`: tệp giao diện thiết kế theo chuẩn Qt Designer (QMainWindow, lưới 2x2 và thứ tự Tab cho 8 nút).
- `assets/`: 8 ảnh PNG kích thước 256x256 tự vẽ cho 4 cặp trạng thái ON/OFF (`tb1_off.png` đến `tb4_on.png`).
- `tests/test_gui.py`: kiểm thử tự động bằng `unittest` và `PyQt5.QtTest.QTest`.
- `screenshots/`: ảnh chụp ứng dụng tại các bước 01 (`0000.png`), 03 (`1010.png`) và 09 (`1111.png`).
- `requirements.txt`: danh sách gói cần cài.
- `TEST_RESULTS.md`: kết quả chạy thử và kiểm thử thực tế.

## Cách cài đặt và chạy (Windows PowerShell)

Mở PowerShell tại thư mục `DieuKhien4ThietBi`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Nếu máy chỉ cài sẵn một phiên bản Python 3.10–3.12, có thể thay dòng đầu bằng `python -m venv .venv`. Đường dẫn tới `.ui` và `assets/` được tính theo vị trí tệp `main.py` nên có thể chạy chương trình từ thư mục khác.

Chạy kiểm thử tự động:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Đổi tên thiết bị

Mã `TB1` đến `TB4` được giữ cố định. Nếu cần đổi tên thiết bị (ví dụ theo danh sách đề bài khác), chỉ cần sửa trường `"name"` trong danh sách `DEVICES` ở đầu tệp `controller.py`.

## Chế độ hoạt động và giới hạn

- Chương trình chạy ngoại tuyến ở chế độ **Mô phỏng** cục bộ (hiển thị nhãn `Chế độ: Mô phỏng` trên cửa sổ), mỗi lần mở lại sẽ đặt toàn bộ 4 thiết bị về OFF (`0/4`).
- Chưa kết nối phần cứng thật (ESP32, cổng COM, MQTT, relay) và chưa ghép phần đọc cảm biến Firebase do không nằm trong yêu cầu cơ bản.
- Tệp `ui/main_window.ui` được kiểm chứng bằng cách nạp trực tiếp qua `PyQt5.uic.loadUi`, chưa mở sửa trực tiếp trên phần mềm `Qt Designer` do máy thử chưa cài `designer.exe`.
