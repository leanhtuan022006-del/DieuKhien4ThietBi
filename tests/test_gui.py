import itertools
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QImage
from PyQt5.QtTest import QTest
from PyQt5.QtWidgets import QApplication, QLabel, QPushButton

from controller import DEVICES, DeviceController
from main import ASSETS_DIR, MainWindow


def image_diff(actual_img, ref_img):
    """Tính sai khác trung bình theo pixel sau khi đưa ảnh mẫu về cùng kích thước."""
    size = actual_img.size()
    a = actual_img.convertToFormat(QImage.Format_ARGB32_Premultiplied)
    b = (
        ref_img.scaled(size, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
        if ref_img.size() != size
        else ref_img
    ).convertToFormat(QImage.Format_ARGB32_Premultiplied)

    pa, pb = a.constBits(), b.constBits()
    n = a.byteCount()
    pa.setsize(n)
    pb.setsize(n)
    return sum(abs(x - y) for x, y in zip(bytes(pa), bytes(pb))) / n


def to_bits(states):
    return "".join("1" if s else "0" for s in states)


class TestDeviceControlGUI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.ref_images = {}
        for item in DEVICES:
            for state, fname in ((False, item["off_img"]), (True, item["on_img"])):
                img = QImage(str(ASSETS_DIR / fname))
                if img.isNull():
                    raise AssertionError(f"Không nạp được ảnh mẫu {fname}")
                cls.ref_images[(item["id"], state)] = img

    def setUp(self):
        self.win = MainWindow()
        self.win.show()
        QTest.qWaitForWindowExposed(self.win)
        self.app.processEvents()

    def tearDown(self):
        self.win.close()
        self.win.deleteLater()
        self.app.processEvents()

    def check_ui(self, expected, info):
        self.assertEqual(
            self.win.findChild(QLabel, "lblCount").text(),
            f"Đang bật {sum(expected)}/4",
            f"[{info}] Sai bộ đếm",
        )
        self.assertIn("Mô phỏng", self.win.findChild(QLabel, "lblMode").text())

        for idx, is_on in enumerate(expected):
            i = idx + 1
            exp_text = "ON" if is_on else "OFF"

            # Nhãn trạng thái
            lbl_state = self.win.findChild(QLabel, f"lblState{i}")
            self.assertEqual(lbl_state.text(), exp_text, f"[{info}] Sai nhãn TB{i}")

            # Màu đèn chỉ thị (xanh khi ON, xám khi OFF)
            lbl_led = self.win.findChild(QLabel, f"lblLed{i}")
            led_img = lbl_led.grab().toImage()
            color = led_img.pixelColor(led_img.width() // 2, led_img.height() // 2)
            if is_on:
                self.assertGreater(color.green() - color.red(), 40, f"[{info}] Đèn TB{i} chưa xanh")
            else:
                self.assertLess(abs(color.green() - color.red()), 25, f"[{info}] Đèn TB{i} chưa xám")

            # Ảnh trên QLabel so với ảnh mẫu đúng trạng thái và ngược trạng thái
            pm = self.win.findChild(QLabel, f"imgDevice{i}").pixmap()
            self.assertIsNotNone(pm)
            self.assertFalse(pm.isNull())
            actual_img = pm.toImage()
            d_ok = image_diff(actual_img, self.ref_images[(i, is_on)])
            d_opp = image_diff(actual_img, self.ref_images[(i, not is_on)])
            self.assertLess(d_ok, 4.0, f"[{info}] Ảnh TB{i} không khớp mẫu {exp_text} (diff={d_ok:.2f})")
            self.assertGreater(d_opp, d_ok + 6.0, f"[{info}] Ảnh TB{i} không tách biệt với trạng thái ngược")

            # Giữ nguyên nhãn và trạng thái khả dụng của 2 nút
            btn_on = self.win.findChild(QPushButton, f"btnOn{i}")
            btn_off = self.win.findChild(QPushButton, f"btnOff{i}")
            self.assertEqual(btn_on.text(), "ON")
            self.assertEqual(btn_off.text(), "OFF")
            self.assertTrue(btn_on.isEnabled())
            self.assertTrue(btn_off.isEnabled())

    def reset_to(self, initial):
        self.win.controller.reset()
        for i, val in enumerate(initial, start=1):
            self.win.controller.set_device(i, val)
        self.win.render()
        self.app.processEvents()
        self.check_ui(initial, f"Khôi phục {to_bits(initial)}")

    def test_all_128_combinations(self):
        total = 0
        changed = 0
        unchanged = 0

        for initial in itertools.product((False, True), repeat=4):
            for i in range(1, 5):
                for target in (True, False):
                    btn_name = f"btn{'On' if target else 'Off'}{i}"
                    expected = list(initial)
                    expected[i - 1] = target
                    expected = tuple(expected)

                    with self.subTest(start=to_bits(initial), btn=btn_name, want=to_bits(expected)):
                        self.reset_to(initial)
                        btn = self.win.findChild(QPushButton, btn_name)
                        QTest.mouseClick(btn, Qt.LeftButton)
                        self.app.processEvents()

                        actual = tuple(self.win.controller.get_states())
                        msg = f"đầu={to_bits(initial)}, bấm={btn_name}, mong đợi={to_bits(expected)}, thực tế={to_bits(actual)}"
                        self.assertEqual(actual, expected, msg)
                        self.check_ui(expected, msg)

                        total += 1
                        if expected != initial:
                            changed += 1
                        else:
                            unchanged += 1

        self.assertEqual(total, 128)
        self.assertEqual(changed, 64)
        self.assertEqual(unchanged, 64)
        print(f"\nĐã chạy đủ {total}/128 trường hợp ({changed} đổi trạng thái, {unchanged} giữ nguyên).")

    def test_10_step_acceptance(self):
        steps = [
            ("01", None, (False, False, False, False)),
            ("02", "btnOn1", (True, False, False, False)),
            ("03", "btnOn3", (True, False, True, False)),
            ("04", "btnOn3", (True, False, True, False)),
            ("05", "btnOff1", (False, False, True, False)),
            ("06", "btnOff1", (False, False, True, False)),
            ("07", "btnOn4", (False, False, True, True)),
            ("08", "btnOn2", (False, True, True, True)),
            ("09", "btnOn1", (True, True, True, True)),
        ]
        for step, btn_name, expected in steps:
            if btn_name:
                QTest.mouseClick(self.win.findChild(QPushButton, btn_name), Qt.LeftButton)
                self.app.processEvents()
            self.check_ui(expected, f"Bước {step}")

        # Bước 10: đóng rồi mở lại -> 0000
        self.win.close()
        self.win.deleteLater()
        self.app.processEvents()
        self.win = MainWindow()
        self.win.show()
        QTest.qWaitForWindowExposed(self.win)
        self.app.processEvents()
        self.check_ui((False, False, False, False), "Bước 10")

    def test_assets_files(self):
        sizes = set()
        for item in DEVICES:
            img_off = QImage(str(ASSETS_DIR / item["off_img"]))
            img_on = QImage(str(ASSETS_DIR / item["on_img"]))
            self.assertFalse(img_off.isNull())
            self.assertFalse(img_on.isNull())
            self.assertEqual(img_off.size(), img_on.size())
            sizes.add((img_off.width(), img_off.height()))
            self.assertGreater(image_diff(img_off, img_on), 10.0)
        self.assertEqual(len(sizes), 1)

        for a, b in itertools.combinations(DEVICES, 2):
            ia = QImage(str(ASSETS_DIR / a["on_img"]))
            ib = QImage(str(ASSETS_DIR / b["on_img"]))
            self.assertGreater(image_diff(ia, ib), 12.0)

    def test_invalid_device_ids(self):
        ctrl = DeviceController()
        ctrl.set_device(1, True)
        ctrl.set_device(3, True)
        before = ctrl.get_states()

        for bad_id in (0, 5):
            with self.assertRaises(ValueError):
                ctrl.set_device(bad_id, True)
            self.assertEqual(ctrl.get_states(), before)

    def test_rapid_clicks(self):
        clicks = [
            ("btnOn1", 0, True), ("btnOn2", 1, True), ("btnOff1", 0, False),
            ("btnOn4", 3, True), ("btnOn3", 2, True), ("btnOff2", 1, False),
            ("btnOn2", 1, True), ("btnOff4", 3, False), ("btnOff3", 2, False),
            ("btnOn1", 0, True), ("btnOff1", 0, False), ("btnOn3", 2, True),
        ]
        expected = [False, False, False, False]
        for btn_name, idx, val in clicks:
            QTest.mouseClick(self.win.findChild(QPushButton, btn_name), Qt.LeftButton)
            expected[idx] = val
        self.app.processEvents()
        self.check_ui(tuple(expected), "Bấm nhanh")

    def test_keyboard_tab_and_space(self):
        order = ["btnOn1", "btnOff1", "btnOn2", "btnOff2", "btnOn3", "btnOff3", "btnOn4", "btnOff4"]
        self.win.findChild(QPushButton, order[0]).setFocus()
        self.app.processEvents()

        visited = [self.win.focusWidget().objectName()]
        for _ in range(len(order) - 1):
            QTest.keyClick(self.win.focusWidget(), Qt.Key_Tab)
            self.app.processEvents()
            visited.append(self.win.focusWidget().objectName())
        self.assertEqual(visited, order)

        btn_on2 = self.win.findChild(QPushButton, "btnOn2")
        btn_on2.setFocus()
        QTest.keyClick(btn_on2, Qt.Key_Space)
        self.app.processEvents()
        self.check_ui((False, True, False, False), "Phím Space ON TB2")

        btn_off2 = self.win.findChild(QPushButton, "btnOff2")
        btn_off2.setFocus()
        QTest.keyClick(btn_off2, Qt.Key_Space)
        self.app.processEvents()
        self.check_ui((False, False, False, False), "Phím Space OFF TB2")

    def test_resize_window(self):
        self.win.resize(self.win.minimumSize())
        self.app.processEvents()
        self.check_ui((False, False, False, False), "Thu nhỏ tối thiểu")

        self.win.resize(1200, 860)
        self.app.processEvents()
        self.check_ui((False, False, False, False), "Phóng to")

    def test_run_from_other_directory(self):
        code = (
            f"import sys; sys.path.insert(0, {str(PROJECT_DIR)!r}); "
            "from PyQt5.QtWidgets import QApplication; from main import MainWindow; "
            "app = QApplication([]); w = MainWindow(); w.set_device(3, True); "
            "assert w.lblCount.text() == 'Đang bật 1/4'; w.close(); print('OK')"
        )
        with tempfile.TemporaryDirectory() as tmp:
            res = subprocess.run([sys.executable, "-c", code], cwd=tmp, capture_output=True, text=True, timeout=30)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("OK", res.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
