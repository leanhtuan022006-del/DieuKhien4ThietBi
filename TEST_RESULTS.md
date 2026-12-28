# Kết quả kiểm thử - Điều khiển 4 thiết bị (PyQt5)

## Môi trường thử nghiệm

- Hệ điều hành: Windows (PowerShell 5.1)
- Python: 3.12.8
- Thư viện: PyQt5 5.15.11, PyQt5-sip 12.17.2, PyQt5-Qt5 5.15.2 (Qt 5.15.2)

Ghi chú môi trường: trước đó có thử cài bản mới nhất `PyQt5==5.15.12` + `PyQt5-sip==12.20.2` (trên cả Python 3.15.2 và 3.12.8) nhưng bị lỗi `0xC0000005` trong `VCRUNTIME140.dll` lúc gọi `QApplication`. Chuyển về Python 3.12.8 và ghim `PyQt5==5.15.11` trong `requirements.txt` thì chạy ổn định.

## Kiểm thử tự động (`tests/test_gui.py`)

Lệnh chạy tại thư mục `DieuKhien4ThietBi`:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Kết quả đạt 8/8 nhóm kiểm thử (0 lỗi, 0 thất bại):

- `test_all_128_combinations`: chạy đủ 128/128 trường hợp từ 16 tổ hợp trạng thái đầu nhân 8 nút bấm (64 ca đổi trạng thái và 64 ca bấm lặp giữ nguyên). Trước mỗi lần bấm đều đặt lại và kiểm tra trạng thái đầu; sau khi bấm `QTest.mouseClick` đối chiếu 4 nhãn ON/OFF, màu đèn xanh/xám, 4 ảnh hiển thị so với ảnh mẫu trong `assets/`, bộ đếm `lblCount` và trạng thái 8 nút.
- `test_10_step_acceptance`: chạy liền mạch 10 bước theo bảng nghiệm thu từ `0000` -> `1000` -> `1010` -> `1010` -> `0010` -> `0010` -> `0011` -> `0111` -> `1111`, sau đó đóng cửa sổ và mở cửa sổ mới về lại `0000` (`Đang bật 0/4`).
- `test_assets_files`: đọc độc lập 8 tệp ảnh trong `assets/`, xác nhận không lỗi, cùng kích thước 256x256, mỗi cặp ON/OFF khác nhau rõ và 4 thiết bị khác nhau.
- `test_invalid_device_ids`: gọi `DeviceController.set_device` với mã 0 và 5, xác nhận bị từ chối (`ValueError`) và không làm thay đổi 4 trạng thái hiện tại.
- `test_rapid_clicks`: bấm liên tiếp nhanh nhiều nút, trạng thái cuối khớp mong đợi.
- `test_keyboard_tab_and_space`: nhấn `Tab` đi đúng thứ tự `btnOn1 -> btnOff1 -> ... -> btnOn4 -> btnOff4` và nhấn `Space` bật/tắt được thiết bị.
- `test_resize_window`: thu nhỏ về kích thước tối thiểu (660x520) và phóng to (1200x860), các khung, nút và ảnh hiển thị bình thường.
- `test_run_from_other_directory`: khởi chạy `MainWindow` từ thư mục làm việc khác, vẫn nạp được `.ui` và ảnh.

## Kiểm tra ảnh chụp giao diện

Đã mở ứng dụng thật ở kích thước 820x640, bấm nút theo đúng các bước và chụp 3 trạng thái:

- `screenshots/0000.png` (bước 01): hiện đủ 4 khung và 8 nút, không mất dấu tiếng Việt, 4 đèn xám, 4 nhãn OFF, 4 ảnh OFF và bộ đếm `Đang bật 0/4`.
- `screenshots/1010.png` (bước 03): `Đang bật 2/4`, TB1 (Quạt) và TB3 (Máy bơm) sáng đèn xanh kèm ảnh ON, TB2 (Đèn) và TB4 (Điều hòa) giữ OFF; khung TB3 có viền xanh và dòng trạng thái dưới cùng ghi `Thao tác gần nhất: TB3 - Máy bơm -> ON`.
- `screenshots/1111.png` (bước 09): `Đang bật 4/4`, cả 4 thiết bị sáng đèn xanh, hiện đúng ảnh ON và dòng trạng thái ghi `Thao tác gần nhất: TB1 - Quạt -> ON`.

## Chạy lại từ bản sao sạch (`DieuKhien4ThietBi.zip`)

Đã giải nén `DieuKhien4ThietBi.zip` vào một thư mục mới và chạy lại theo đúng trình tự cài đặt:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

- Cài gói từ `requirements.txt` thành công (`PyQt5==5.15.11`, `PyQt5-sip==12.17.2`, `PyQt5-Qt5==5.15.2`).
- Mở ứng dụng `main.py` hiện đúng cửa sổ `Điều khiển 4 thiết bị (Mô phỏng)` và đóng gọn không phát sinh lỗi.
- Bộ kiểm thử tự động trên bản sao sạch đạt 8/8 nhóm kiểm thử (`64.89s`), đủ 128/128 trường hợp (64 đổi trạng thái, 64 giữ nguyên).

## Phần chưa kiểm chứng

- Chưa thử với phần cứng thật (ESP32, cổng COM, relay, MQTT) hoặc đọc cảm biến Firebase vì chương trình chạy ở chế độ mô phỏng cục bộ.
- Chưa mở tệp `ui/main_window.ui` trực tiếp trên phần mềm `Qt Designer` do máy thử không cài sẵn `designer.exe`; tệp được kiểm chứng bằng cách nạp trực tiếp qua `PyQt5.uic.loadUi`.
