# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức", "bajie": "Thái Sơn", "villager": "Thanh Bình", "granny": "Ngọc Linh", "impboss": "Quốc Tuấn", "impscout": "Hải Đăng", "hacphong": "Đức Trí", "satang": "Minh Triết", "wboss": "Quốc Tuấn", "wimp": "Hải Đăng", "bachlong": "Adam", "cuuvi": "Quỳnh Anh", "honghai": "Xuân Vĩnh", "ngochoang": "Đức Trí", "quanam": "Mỹ Duyên", "thienvuong": "Quốc Tuấn", "longve": "Quốc Tuấn", "tbkt": "Phạm Tuyên", "tquan": "Hải Đăng", "hacnha": "Thiện Minh", "bachcot": "Ngọc Huyền", "impb": "Thanh Bình", "fakem": "Adam bựa", "r001": "Quốc Tuấn"}
LINES = [
 ('l1', 'minh', 'Hệ thống, nhận diện loại hỏa diễm vừa rồi.', None, 0.3),
 ('l2', 'sys', 'Hỏa lực có đặc tính tam muội. Nhiệt lượng tập trung cao, khả năng bám mục tiêu lớn. Không phải lửa thông thường.', None, 0.3),
 ('l3', 'minh', 'Có cách chống lại không?', None, 0.3),
 ('l4', 'sys', 'Chưa có dữ liệu đủ tin cậy. Nước thông thường không đảm bảo dập tắt.', None, 0.3),
 ('l5', 'wukong', 'Ta từng gặp nhiều yêu quái dùng lửa. Nhưng ngọn lửa này khác hẳn.', None, 0.3),
 ('l6', 'satang', 'Hắn còn rất trẻ, nhưng sức mạnh đã vượt xa nhiều yêu tướng.', None, 0.3),
 ('l7', 'bachlong', 'Ta còn cảm nhận một nguồn năng lượng khác bên dưới ngọn núi. Không giống long khí hay yêu khí.', None, 0.3),
 ('l8', 'sys', 'Phát hiện tín hiệu tương đồng Project Guardian. Vị trí: sâu bên dưới Hỏa Vân Sơn. Khả năng tương đồng: sáu mươi ba phần trăm.', None, 0.3),
 ('l9', 'bajie', 'Sư phụ, nếu thứ dưới núi làm lửa mạnh hơn, chúng ta có thể lấy nó chế tạo lò nướng không?', None, 0.3),
 ('l10', 'bajie', 'Ta chỉ hỏi về mặt nghiên cứu thôi.', None, 0.5),
 ('l11', 'r001', 'Lớp vỏ ngoài bị cháy xém. Lõi năng lượng vẫn hoạt động, hiệu suất giảm bốn mươi phần trăm.', None, 0.3),
 ('l12', 'bajie', 'Đó là mức hiệu suất bình thường của ta mỗi buổi sáng.', None, 0.3),
 ('l13', 'wukong', 'Ngươi thì lúc nào cũng thế.', None, 0.5),
]
KIND = {
 'l1': ('confused', 'neutral'),
 'l2': ('sys', 'neutral'),
 'l3': ('confused', 'neutral'),
 'l4': ('sys', 'neutral'),
 'l5': ('deadpan', 'neutral'),
 'l6': ('deadpan', 'neutral'),
 'l7': ('deadpan', 'neutral'),
 'l8': ('sys', 'neutral'),
 'l9': ('scheme', 'confused'),
 'l10': ('plead', 'neutral'),
 'l11': ('sys', 'neutral'),
 'l12': ('smug', 'confused'),
 'l13': ('deadpan', 'neutral'),
}
