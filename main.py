import sys
from pathlib import Path

from PyQt5 import uic
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import QApplication, QFrame, QLabel, QMainWindow, QPushButton

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from controller import DEVICES, DeviceController, device_label

UI_FILE = BASE_DIR / "ui" / "main_window.ui"
ASSETS_DIR = BASE_DIR / "assets"

LED_ON_STYLE = "background-color: #2E7D32; border-radius: 7px; border: 1px solid #1B5E20;"
LED_OFF_STYLE = "background-color: #9CA3AF; border-radius: 7px; border: 1px solid #6B7280;"

STATE_ON_STYLE = (
    "background-color: #E8F5E9; color: #1B5E20; border: 1px solid #81C784;"
    "border-radius: 4px; padding: 2px 8px; font-weight: bold; min-width: 34px;"
)
STATE_OFF_STYLE = (
    "background-color: #F3F4F6; color: #4B5563; border: 1px solid #D1D5DB;"
    "border-radius: 4px; padding: 2px 8px; font-weight: bold; min-width: 34px;"
)

CARD_NORMAL_STYLE = "background-color: #FFFFFF; border: 1px solid #CCCCCC; border-radius: 6px;"
CARD_ACTIVE_STYLE = "background-color: #FFFFFF; border: 2px solid #1565C0; border-radius: 6px;"


class MainWindow(QMainWindow):
    def __init__(self, controller=None):
        super().__init__()
        self.controller = controller if controller is not None else DeviceController()
        uic.loadUi(str(UI_FILE), self)

        self.cards = {}
        self.led_labels = {}
        self.state_labels = {}
        self.img_labels = {}
        self.on_buttons = {}
        self.off_buttons = {}
        self.pixmaps = {}

        self._setup_widgets()
        self._load_images()
        self._connect_buttons()
        self.render()

    def _setup_widgets(self):
        for item in DEVICES:
            i = item["id"]
            self.cards[i] = self.findChild(QFrame, f"cardDevice{i}")
            self.led_labels[i] = self.findChild(QLabel, f"lblLed{i}")
            self.state_labels[i] = self.findChild(QLabel, f"lblState{i}")
            self.img_labels[i] = self.findChild(QLabel, f"imgDevice{i}")
            self.on_buttons[i] = self.findChild(QPushButton, f"btnOn{i}")
            self.off_buttons[i] = self.findChild(QPushButton, f"btnOff{i}")

            name_lbl = self.findChild(QLabel, f"lblName{i}")
            name_lbl.setText(device_label(i))

        self.lblMode.setText("Chế độ: Mô phỏng")

    def _load_images(self):
        # Nạp sẵn 8 ảnh vào bộ nhớ để không phải đọc lại đĩa mỗi lần nhấn nút
        for item in DEVICES:
            i = item["id"]
            for state, fname in ((False, item["off_img"]), (True, item["on_img"])):
                img_path = ASSETS_DIR / fname
                if not img_path.is_file():
                    raise FileNotFoundError(f"Thiếu tệp ảnh: {fname}")
                pm = QPixmap(str(img_path))
                if pm.isNull():
                    raise ValueError(f"Không đọc được ảnh: {fname}")
                self.pixmaps[(i, state)] = pm

    def _connect_buttons(self):
        for item in DEVICES:
            i = item["id"]
            self.on_buttons[i].clicked.connect(lambda checked=False, k=i: self.set_device(k, True))
            self.off_buttons[i].clicked.connect(lambda checked=False, k=i: self.set_device(k, False))

    def _update_image(self, device_id, is_on):
        lbl = self.img_labels[device_id]
        pm = self.pixmaps[(device_id, is_on)]
        rect = lbl.contentsRect()
        if rect.width() > 20 and rect.height() > 20:
            w = max(96, rect.width() - 8)
            h = max(96, rect.height() - 8)
        else:
            w, h = 148, 148
        lbl.setPixmap(pm.scaled(w, h, Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def set_device(self, device_id, target):
        self.controller.set_device(device_id, target)
        self.render()

    def render(self):
        states = self.controller.get_states()
        last_id = self.controller.last_device_id

        for item in DEVICES:
            i = item["id"]
            is_on = states[i - 1]

            self._update_image(i, is_on)

            self.state_labels[i].setText("ON" if is_on else "OFF")
            self.state_labels[i].setStyleSheet(STATE_ON_STYLE if is_on else STATE_OFF_STYLE)
            self.led_labels[i].setStyleSheet(LED_ON_STYLE if is_on else LED_OFF_STYLE)
            card_style = CARD_ACTIVE_STYLE if last_id == i else CARD_NORMAL_STYLE
            self.cards[i].setStyleSheet(f"QFrame#cardDevice{i} {{ {card_style} }}")

        self.lblCount.setText(f"Đang bật {sum(states)}/4")
        self.lblLastEvent.setText(self.controller.last_message)

    def _refresh_images(self):
        if self.pixmaps:
            states = self.controller.get_states()
            for item in DEVICES:
                i = item["id"]
                self._update_image(i, states[i - 1])

    def showEvent(self, event):
        super().showEvent(event)
        self._refresh_images()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._refresh_images()


if __name__ == "__main__":
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
