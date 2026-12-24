# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức", "bajie": "Thái Sơn", "villager": "Thanh Bình", "granny": "Ngọc Linh", "impboss": "Quốc Tuấn", "impscout": "Hải Đăng", "hacphong": "Đức Trí", "satang": "Minh Triết", "wboss": "Quốc Tuấn", "wimp": "Hải Đăng", "bachlong": "Adam", "cuuvi": "Quỳnh Anh", "nguu": "Quốc Tuấn", "honghai": "Xuân Vĩnh", "ngochoang": "Đức Trí", "quanam": "Mỹ Duyên", "thienvuong": "Quốc Tuấn", "longve": "Quốc Tuấn", "tbkt": "Phạm Tuyên", "tquan": "Hải Đăng", "hacnha": "Thiện Minh", "bachcot": "Ngọc Huyền", "impb": "Thanh Bình", "fakem": "Adam bựa", "r001": "Quốc Tuấn"}
LINES = [
 ('l1', 'bajie', 'Này nhóc, đã vào đội thì phải có trách nhiệm đóng góp.', None, 0.3),
 ('l2', 'honghai', 'Ta đóng góp bằng sức mạnh.', None, 0.3),
 ('l3', 'bajie', 'Còn tiền ăn?', None, 0.3),
 ('l4', 'honghai', 'Ngươi ăn nhiều nhất thì ngươi trả!', None, 0.3),
 ('l5', 'r001', 'Xin chào. Tôi là đơn vị hỗ trợ chiến đấu R001.', None, 0.3),
 ('l6', 'honghai', 'Ngươi trông như cái nồi bị cháy.', None, 0.3),
 ('l7', 'r001', 'Nhận xét không có giá trị kỹ thuật.', None, 0.3),
 ('l8', 'bajie', 'Ha ha! Robot cũng biết tự ái!', None, 0.3),
 ('l9', 'sys', 'Phát hiện tín hiệu Guardian thứ hai. Vị trí chưa xác định chính xác.', 'Phát hiện tín hiệu Guardian thứ hai. Vị trí chưa xác định chính xác.', 0.3),
 ('l10', 'minh', 'Còn bao nhiêu thứ như vậy nữa?', None, 0.3),
 ('l11', 'sys', 'Không thể xác định. Dữ liệu lưu trữ bị khóa.', None, 0.3),
 ('l12', 'honghai', 'Ta muốn biết thứ đó là gì. Và tại sao nó lại nhắm vào ta.', None, 0.3),
 ('l13', 'minh', 'Được. Từ giờ chuyện đó cũng là mục tiêu của cả đội.', None, 0.3),
 ('l14', 'mys', 'Đối tượng thứ sáu đã được xác nhận. Tiếp tục theo dõi người điều khiển Westward. Danh tính: Lê Minh.', None, 0.4),
]
KIND = {
 'l1': ('smug', 'confused'),
 'l2': ('smug', 'confused'),
 'l3': ('smug', 'confused'),
 'l4': ('rage', 'shock'),
 'l5': ('sys', 'neutral'),
 'l6': ('smug', 'confused'),
 'l7': ('sys', 'neutral'),
 'l8': ('joy', 'neutral'),
 'l9': ('sys', 'neutral'),
 'l10': ('confused', 'neutral'),
 'l11': ('sys', 'neutral'),
 'l12': ('rage', 'shock'),
 'l13': ('deadpan', 'neutral'),
 'l14': ('sys', 'neutral'),
}
