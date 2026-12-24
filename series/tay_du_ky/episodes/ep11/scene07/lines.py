# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức", "bajie": "Thái Sơn", "villager": "Thanh Bình", "granny": "Ngọc Linh", "impboss": "Quốc Tuấn", "impscout": "Hải Đăng", "hacphong": "Đức Trí", "satang": "Minh Triết", "wboss": "Quốc Tuấn", "wimp": "Hải Đăng", "bachlong": "Adam", "cuuvi": "Quỳnh Anh", "honghai": "Xuân Vĩnh", "ngochoang": "Đức Trí", "quanam": "Mỹ Duyên", "thienvuong": "Quốc Tuấn", "longve": "Quốc Tuấn", "tbkt": "Phạm Tuyên", "tquan": "Hải Đăng", "hacnha": "Thiện Minh", "bachcot": "Ngọc Huyền", "impb": "Thanh Bình", "fakem": "Adam bựa", "r001": "Quốc Tuấn"}
LINES = [
 ('l1', 'sys', 'Xác nhận cấu trúc nhân tạo cổ đại. Tín hiệu đồng bộ mạnh hơn. Có dấu hiệu một thiết bị đang hoạt động.', None, 0.3),
 ('l2', 'minh', 'Đây không phải đường hầm khai mỏ bình thường.', None, 0.3),
 ('l3', 'honghai', 'Ta đã bảo các ngươi đừng xuống đây!', None, 0.3),
 ('l4', 'wukong', 'Vậy sao ngươi không nói rõ từ đầu?', None, 0.3),
 ('l5', 'honghai', 'Ta không có nghĩa vụ giải thích!', None, 0.3),
 ('l6', 'r001', 'Phát hiện cấu trúc cơ khí chưa xác định. Cảnh báo: có chuyển động bên trong.', None, 0.3),
 ('l7', 'mys', 'Kích hoạt nguồn năng lượng.', None, 0.3),
 ('l8', 'minh', 'Tất cả lùi khỏi cánh cửa!', None, 0.3),
 ('l9', 'honghai', 'Không thể nào!', None, 0.3),
 ('l10', 'sys', 'Cấu trúc cổ đại đang hấp thụ năng lượng hỏa hệ. Nguy cơ mất kiểm soát tăng cao.', None, 0.5),
 ('l11', 'bajie', 'Cánh cửa này có bảo hành không?', None, 0.3),
 ('l12', 'sys', 'Bảo hành đã hết từ mấy nghìn năm trước.', None, 0.3),
 ('l13', 'bajie', 'Vậy thì không nên mua.', None, 0.5),
]
KIND = {
 'l1': ('sys', 'neutral'),
 'l2': ('confused', 'neutral'),
 'l3': ('rage', 'shock'),
 'l4': ('smug', 'confused'),
 'l5': ('rage', 'shock'),
 'l6': ('sys', 'neutral'),
 'l7': ('sys', 'neutral'),
 'l8': ('panic', 'neutral'),
 'l9': ('panic', 'neutral'),
 'l10': ('sys', 'neutral'),
 'l11': ('plead', 'neutral'),
 'l12': ('sys', 'neutral'),
 'l13': ('deadpan', 'neutral'),
}
