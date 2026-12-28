# Danh sách 4 thiết bị (giữ mã TB1-TB4 cố định, có thể đổi tên tại đây)
DEVICES = [
    {"id": 1, "code": "TB1", "name": "Quạt", "on_img": "tb1_on.png", "off_img": "tb1_off.png"},
    {"id": 2, "code": "TB2", "name": "Đèn", "on_img": "tb2_on.png", "off_img": "tb2_off.png"},
    {"id": 3, "code": "TB3", "name": "Máy bơm", "on_img": "tb3_on.png", "off_img": "tb3_off.png"},
    {"id": 4, "code": "TB4", "name": "Điều hòa", "on_img": "tb4_on.png", "off_img": "tb4_off.png"},
]


def device_label(device_id):
    item = DEVICES[device_id - 1]
    return f"{item['code']} - {item['name']}"


class DeviceController:
    def __init__(self):
        self.states = [False, False, False, False]
        self.last_device_id = None
        self.last_message = "Thao tác gần nhất: Chưa có"

    def _check_id(self, device_id):
        if isinstance(device_id, bool) or not isinstance(device_id, int):
            raise ValueError(f"Mã thiết bị không hợp lệ: {device_id}")
        if device_id < 1 or device_id > 4:
            raise ValueError(f"Mã thiết bị phải nằm trong khoảng 1..4 (nhận {device_id})")
        return device_id - 1

    def set_device(self, device_id, target):
        idx = self._check_id(device_id)
        new_state = bool(target)
        changed = self.states[idx] != new_state
        self.states[idx] = new_state

        name = device_label(device_id)
        status = "ON" if new_state else "OFF"
        self.last_device_id = device_id
        if changed:
            self.last_message = f"Thao tác gần nhất: {name} -> {status}"
        else:
            self.last_message = f"Thao tác gần nhất: {name} giữ nguyên ({status})"
        return changed

    def get_state(self, device_id):
        idx = self._check_id(device_id)
        return self.states[idx]

    def get_states(self):
        return list(self.states)

    def active_count(self):
        return sum(self.states)

    def reset(self):
        self.states = [False, False, False, False]
        self.last_device_id = None
        self.last_message = "Thao tác gần nhất: Chưa có"
