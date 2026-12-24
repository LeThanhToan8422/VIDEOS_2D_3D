# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức", "bajie": "Thái Sơn", "villager": "Thanh Bình", "granny": "Ngọc Linh", "impboss": "Quốc Tuấn", "impscout": "Hải Đăng", "hacphong": "Đức Trí", "satang": "Minh Triết", "wboss": "Quốc Tuấn", "wimp": "Hải Đăng", "bachlong": "Adam", "cuuvi": "Quỳnh Anh", "nguu": "Quốc Tuấn", "nhilang": "Thiện Minh", "haotk": "Hải Đăng", "honghai": "Xuân Vĩnh", "ngochoang": "Đức Trí", "quanam": "Mỹ Duyên", "thienvuong": "Quốc Tuấn", "longve": "Quốc Tuấn", "tbkt": "Phạm Tuyên", "tquan": "Hải Đăng", "hacnha": "Thiện Minh", "bachcot": "Ngọc Huyền", "impb": "Thanh Bình", "fakem": "Adam bựa", "r001": "Quốc Tuấn"}
LINES = [
 ('l1', 'hacphong', 'Đặt nó vào.', None, 0.3),
 ('l2', 'impb', 'Đại vương, thiết bị này đang phát ra năng lượng rất mạnh. Chúng ta chưa biết nó có thể gây ra chuyện gì.', None, 0.3),
 ('l3', 'hacphong', 'Ta không cần biết nó muốn làm gì. Ta chỉ cần biết nó có thể cho ta thứ gì.', None, 0.3),
 ('l4', 'impb', 'Nhưng linh mạch bên ngoài đang cạn dần.', None, 0.3),
 ('l5', 'hacphong', 'Một ngọn núi có thể thay thế. Một cơ hội để kiểm soát cả mạng lưới cổ đại thì không.', None, 0.3),
 ('l6', 'mys', 'Project Guardian. Core network. Partial connection. Core Regulator detected. Energy flow unstable.', 'Project Guardian. Core network. Kết nối một phần. Phát hiện Core Regulator. Dòng năng lượng không ổn định.', 0.3),
 ('l7', 'hacphong', 'Ha ha! Cuối cùng! Mở khóa cấp năng lượng thứ nhất!', None, 0.3),
 ('l8', 'mys', 'Cảnh báo. Dòng năng lượng vượt giới hạn an toàn. Yêu cầu xác nhận người điều khiển.', None, 0.3),
 ('l9', 'hacphong', 'Không đầy đủ cũng được. Khởi động!', None, 0.3),
 ('l10', 'mys', 'Core network active. Guardian unit standby.', 'Core network đã kích hoạt. Guardian unit ở chế độ chờ.', 0.3),
 ('l11', 'hacphong', 'Thứ này còn lớn hơn ta tưởng.', None, 0.5),
]
KIND = {
 'l1': ('rage', 'shock'),
 'l2': ('plead', 'neutral'),
 'l3': ('deadpan', 'neutral'),
 'l4': ('plead', 'neutral'),
 'l5': ('rage', 'shock'),
 'l6': ('sys', 'neutral'),
 'l7': ('joy', 'neutral'),
 'l8': ('sys', 'neutral'),
 'l9': ('rage', 'shock'),
 'l10': ('sys', 'neutral'),
 'l11': ('shock', 'neutral'),
}
