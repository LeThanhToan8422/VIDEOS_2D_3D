# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức", "bajie": "Thái Sơn", "villager": "Thanh Bình", "granny": "Ngọc Linh", "impboss": "Quốc Tuấn", "impscout": "Hải Đăng", "hacphong": "Đức Trí", "satang": "Minh Triết", "wboss": "Quốc Tuấn", "wimp": "Hải Đăng", "bachlong": "Adam", "cuuvi": "Quỳnh Anh", "ngochoang": "Đức Trí", "quanam": "Mỹ Duyên", "thienvuong": "Quốc Tuấn", "longve": "Quốc Tuấn", "tbkt": "Phạm Tuyên", "tquan": "Hải Đăng", "hacnha": "Thiện Minh", "bachcot": "Ngọc Huyền", "impb": "Thanh Bình", "fakem": "Adam bựa", "r001": "Quốc Tuấn"}
LINES = [
 ('l1', 'thienvuong', 'Đây là tín hiệu phát ra từ thiết bị của các ngươi. Nó đã gây nhiễu nhiều pháp khí trong khu vực.', None, 0.3),
 ('l2', 'minh', 'Tín hiệu đó đã bị một bên thứ ba can thiệp. Chúng ta cũng là nạn nhân.', None, 0.3),
 ('l3', 'thienvuong', 'Có bằng chứng không?', None, 0.3),
 ('l4', 'minh', 'Đây là bộ phát lại tín hiệu. Nó không thuộc sản phẩm ban đầu của chúng ta.', None, 0.3),
 ('l5', 'ngochoang', 'Ngươi có biết ai đứng sau không?', None, 0.3),
 ('l6', 'minh', 'Chưa. Kẻ đó đã bỏ trốn.', None, 0.3),
 ('l7', 'tbkt', 'Bệ hạ, có thể thiết bị này liên quan đến những vật thể cổ đại từng được ghi nhận trong hồ sơ mật.', 'Bệ hạ, có thể thiết bị này liên quan đến những vật thể cổ đại từng được ghi nhận trong hồ sơ mật.', 0.3),
 ('l8', 'ngochoang', 'Không cần nói thêm.', None, 0.3),
 ('l9', 'minh', 'Xem ra Thiên Đình biết nhiều hơn những gì đang nói.', None, 0.3),
 ('l10', 'ngochoang', 'Ngươi đến đây để trả lời câu hỏi, không phải để hỏi ngược lại.', None, 0.3),
 ('l11', 'wukong', 'Nếu các ngươi biết chuyện gì đang xảy ra mà vẫn giấu, đừng trách ta không nể mặt.', None, 0.3),
 ('l12', 'thienvuong', 'Tôn Ngộ Không! Đây là Điện Lăng Tiêu!', None, 0.3),
 ('l13', 'wukong', 'Ta biết. Ta từng đến đây rồi.', None, 0.3),
 ('l14', 'minh', 'Chúng ta đến để làm rõ sự việc. Không phải để đánh nhau.', None, 0.5),
]
KIND = {
 'l1': ('rage', 'shock'),
 'l2': ('scheme', 'confused'),
 'l3': ('rage', 'shock'),
 'l4': ('deadpan', 'neutral'),
 'l5': ('deadpan', 'neutral'),
 'l6': ('deadpan', 'neutral'),
 'l7': ('panic', 'neutral'),
 'l8': ('rage', 'shock'),
 'l9': ('scheme', 'confused'),
 'l10': ('rage', 'shock'),
 'l11': ('rage', 'shock'),
 'l12': ('rage', 'shock'),
 'l13': ('smug', 'confused'),
 'l14': ('plead', 'neutral'),
}
