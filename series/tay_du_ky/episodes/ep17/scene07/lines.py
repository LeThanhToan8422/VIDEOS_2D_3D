# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức", "bajie": "Thái Sơn", "villager": "Thanh Bình", "granny": "Ngọc Linh", "impboss": "Quốc Tuấn", "impscout": "Hải Đăng", "hacphong": "Đức Trí", "satang": "Minh Triết", "wboss": "Quốc Tuấn", "wimp": "Hải Đăng", "bachlong": "Adam", "cuuvi": "Quỳnh Anh", "nguu": "Quốc Tuấn", "nhilang": "Thiện Minh", "haotk": "Hải Đăng", "trankha": "Thiện Minh", "honghai": "Xuân Vĩnh", "ngochoang": "Đức Trí", "quanam": "Mỹ Duyên", "thienvuong": "Quốc Tuấn", "longve": "Quốc Tuấn", "tbkt": "Phạm Tuyên", "tquan": "Hải Đăng", "hacnha": "Thiện Minh", "bachcot": "Ngọc Huyền", "impb": "Thanh Bình", "fakem": "Adam bựa", "r001": "Quốc Tuấn"}
LINES = [
 ('l1', 'trankha', 'Khởi động bản ghi cá nhân.', None, 0.4),
 ('l2', 'mys', 'Đang phát lại dữ liệu lưu trữ.', None, 0.6),
 ('l3', 'mys', 'Nếu có ai tìm được WESTWARD... hãy tìm người điều khiển đầu tiên.', None, 0.8),
 ('l4', 'trankha', 'Ngươi đang ở đâu, Lê Minh?', None, 0.8),
 ('l5', 'mys', 'Đối tượng: Lê Minh. Danh tính: đã xác nhận. Trạng thái: ký ức bị phong tỏa.', None, 0.6),
 ('l6', 'trankha', 'Không thể nào...', None, 0.8),
 ('l7', 'mys', 'Dự án WESTWARD. Đối tượng thứ hai: Trần Kha. Trạng thái: chưa đăng ký.', None, 0.6),
 ('l8', 'trankha', 'Vậy là ngay cả ta cũng nằm trong danh sách...', None, 0.8),
]
KIND = {
 'l1': ('deadpan', 'neutral'),
 'l2': ('sys', 'neutral'),
 'l3': ('sys', 'neutral'),
 'l4': ('sad', 'neutral'),
 'l5': ('sys', 'neutral'),
 'l6': ('shock', 'neutral'),
 'l7': ('sys', 'neutral'),
 'l8': ('sad', 'neutral'),
}
