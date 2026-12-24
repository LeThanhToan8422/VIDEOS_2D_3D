# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức", "bajie": "Thái Sơn", "villager": "Thanh Bình", "granny": "Ngọc Linh", "impboss": "Quốc Tuấn", "impscout": "Hải Đăng", "hacphong": "Đức Trí", "satang": "Minh Triết", "wboss": "Quốc Tuấn", "wimp": "Hải Đăng", "bachlong": "Adam", "cuuvi": "Quỳnh Anh", "honghai": "Xuân Vĩnh", "ngochoang": "Đức Trí", "quanam": "Mỹ Duyên", "thienvuong": "Quốc Tuấn", "longve": "Quốc Tuấn", "tbkt": "Phạm Tuyên", "tquan": "Hải Đăng", "hacnha": "Thiện Minh", "bachcot": "Ngọc Huyền", "impb": "Thanh Bình", "fakem": "Adam bựa", "r001": "Quốc Tuấn"}
LINES = [
 ('l1', 'wukong', 'Lửa khá mạnh đấy!', None, 0.3),
 ('l2', 'honghai', 'Mới khởi động thôi!', None, 0.3),
 ('l3', 'wukong', 'Nóng thật! Lông trên tay ta cháy xém rồi!', None, 0.3),
 ('l4', 'bajie', 'Để ta dạy nhóc con này bài học!', None, 0.3),
 ('l5', 'bajie', 'Ta xin rút lại lời vừa rồi!', None, 0.3),
 ('l6', 'r001', 'Nhiệt độ vượt ngưỡng. Đề nghị rút lui.', None, 0.3),
 ('l7', 'minh', 'Lùi lại! Không được lao vào!', None, 0.3),
 ('l8', 'sys', 'Cảnh báo. Hỏa lực vượt quá khả năng chịu nhiệt của R001. Tiếp tục tiếp xúc có thể làm hỏng lõi năng lượng.', 'Cảnh báo. Hỏa lực vượt quá khả năng chịu nhiệt của rê không không một. Tiếp tục tiếp xúc có thể làm hỏng lõi năng lượng.', 0.3),
 ('l9', 'honghai', 'Thế nào? Còn muốn lên núi nữa không?', None, 0.3),
 ('l10', 'wukong', 'Thằng nhóc này không đơn giản.', None, 0.5),
 ('l11', 'bajie', 'Đại sư huynh, ngươi cháy xém rồi à? Giống con khỉ quay lắm!', None, 0.3),
 ('l12', 'wukong', 'Im đi, heo nướng!', None, 0.3),
 ('l13', 'r001', 'Ghi nhận: hai đối tượng đang cãi nhau trong khi bị tấn công.', None, 0.3),
 ('l14', 'minh', 'Tập trung giúp ta với!', None, 0.5),
]
KIND = {
 'l1': ('joy', 'neutral'),
 'l2': ('joy', 'neutral'),
 'l3': ('panic', 'neutral'),
 'l4': ('rage', 'shock'),
 'l5': ('panic', 'neutral'),
 'l6': ('sys', 'neutral'),
 'l7': ('panic', 'neutral'),
 'l8': ('sys', 'neutral'),
 'l9': ('smug', 'confused'),
 'l10': ('deadpan', 'neutral'),
 'l11': ('joy', 'neutral'),
 'l12': ('rage', 'shock'),
 'l13': ('sys', 'neutral'),
 'l14': ('rage', 'shock'),
}
