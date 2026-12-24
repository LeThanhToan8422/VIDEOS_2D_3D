# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức", "bajie": "Thái Sơn", "villager": "Thanh Bình", "granny": "Ngọc Linh", "impboss": "Quốc Tuấn", "impscout": "Hải Đăng", "hacphong": "Đức Trí", "satang": "Minh Triết", "wboss": "Quốc Tuấn", "wimp": "Hải Đăng", "bachlong": "Adam", "cuuvi": "Quỳnh Anh", "nguu": "Quốc Tuấn", "honghai": "Xuân Vĩnh", "ngochoang": "Đức Trí", "quanam": "Mỹ Duyên", "thienvuong": "Quốc Tuấn", "longve": "Quốc Tuấn", "tbkt": "Phạm Tuyên", "tquan": "Hải Đăng", "hacnha": "Thiện Minh", "bachcot": "Ngọc Huyền", "impb": "Thanh Bình", "fakem": "Adam bựa", "r001": "Quốc Tuấn"}
LINES = [
 ('l1', 'nguu', 'Đường Tam Tạng. Nếu gặp Hắc Phong, đừng xem hắn như một yêu quái bình thường.', None, 0.3),
 ('l2', 'minh', 'Ta hiểu.', None, 0.3),
 ('l3', 'bajie', 'Sư phụ, nếu tìm được thiết bị thì con hết nợ. Sau đó công ty có thể mở rộng.', None, 0.3),
 ('l4', 'minh', 'Trước tiên ngươi phải học cách không vay tiền lung tung.', None, 0.3),
 ('l5', 'bajie', 'Đó là bài học của người thất bại. Còn ta đang chuẩn bị cho vòng gọi vốn tiếp theo.', None, 0.3),
 ('l6', 'wukong', 'Ngươi mà gọi vốn, ta sẽ gọi người đến bắt ngươi.', None, 0.3),
 ('l7', 'sys', 'Core Regulator có khả năng là bộ điều tiết năng lượng thuộc hệ thống cổ đại. Có một tín hiệu tương đồng đang di chuyển về phía tây.', None, 0.3),
 ('l8', 'minh', 'Hắc Phong?', None, 0.3),
 ('l9', 'sys', 'Khả năng cao.', None, 0.3),
 ('l10', 'impb', 'Đại vương, Ngưu Ma Vương đã nhờ Đường Tam Tạng tìm lại Core Regulator.', None, 0.3),
 ('l11', 'mys', 'Tốt. Để chúng tìm.', None, 0.3),
 ('l12', 'impb', 'Ngài không lo họ lấy lại thiết bị sao?', None, 0.3),
 ('l13', 'mys', 'Bởi vì thứ chúng tìm... chỉ là một phần của thứ ta đang cần.', 'Bởi vì thứ chúng tìm, chỉ là một phần của thứ ta đang cần.', 0.4),
]
KIND = {
 'l1': ('deadpan', 'neutral'),
 'l2': ('deadpan', 'neutral'),
 'l3': ('joy', 'neutral'),
 'l4': ('deadpan', 'neutral'),
 'l5': ('smug', 'confused'),
 'l6': ('joy', 'neutral'),
 'l7': ('sys', 'neutral'),
 'l8': ('scheme', 'confused'),
 'l9': ('sys', 'neutral'),
 'l10': ('sys', 'neutral'),
 'l11': ('sys', 'neutral'),
 'l12': ('sys', 'neutral'),
 'l13': ('sys', 'neutral'),
}
