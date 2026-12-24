# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức", "bajie": "Thái Sơn", "villager": "Thanh Bình", "granny": "Ngọc Linh", "impboss": "Quốc Tuấn", "impscout": "Hải Đăng", "hacphong": "Đức Trí", "satang": "Minh Triết", "wboss": "Quốc Tuấn", "wimp": "Hải Đăng", "bachlong": "Adam", "cuuvi": "Quỳnh Anh", "honghai": "Xuân Vĩnh", "ngochoang": "Đức Trí", "quanam": "Mỹ Duyên", "thienvuong": "Quốc Tuấn", "longve": "Quốc Tuấn", "tbkt": "Phạm Tuyên", "tquan": "Hải Đăng", "hacnha": "Thiện Minh", "bachcot": "Ngọc Huyền", "impb": "Thanh Bình", "fakem": "Adam bựa", "r001": "Quốc Tuấn"}
LINES = [
 ('l1', 'minh', 'Ta quay lại một mình để nói chuyện.', None, 0.3),
 ('l2', 'wukong', 'Ngươi điên à? Hắn vừa suýt thiêu chết cả đội.', None, 0.3),
 ('l3', 'minh', 'Nếu hắn muốn giết chúng ta thì đã có cơ hội. Hắn vẫn để dân làng sống dưới núi.', None, 0.3),
 ('l4', 'honghai', 'Ngươi lại đến nộp mạng à?', None, 0.3),
 ('l5', 'minh', 'Ta đến nói chuyện. Ngươi đốt làng để làm gì?', None, 0.3),
 ('l6', 'honghai', 'Bọn chúng sợ ta. Nhìn thấy ta là chạy. Có gì khác nhau đâu?', None, 0.3),
 ('l7', 'minh', 'Sợ hãi không có nghĩa là ngươi phải làm họ sợ hơn.', None, 0.3),
 ('l8', 'honghai', 'Ngươi tưởng mình hiểu ta à?', None, 0.3),
 ('l9', 'minh', 'Không. Nhưng một người càng cố chứng minh mình mạnh, đôi khi càng không muốn ai thấy điểm yếu của mình.', None, 0.3),
 ('l10', 'honghai', 'Bọn chúng đào vào khu vực cấm. Ta đã cảnh cáo rồi. Từ khi chúng đào xuống, ngọn núi bắt đầu nóng lên. Lửa trong người ta cũng không còn ổn định.', None, 0.3),
 ('l11', 'minh', 'Vậy có thể ngươi không phải nguyên nhân duy nhất.', None, 0.3),
 ('l12', 'honghai', 'Đừng tưởng ta cần ngươi giúp!', None, 0.5),
]
KIND = {
 'l1': ('deadpan', 'neutral'),
 'l2': ('rage', 'shock'),
 'l3': ('deadpan', 'neutral'),
 'l4': ('rage', 'shock'),
 'l5': ('deadpan', 'neutral'),
 'l6': ('sad', 'neutral'),
 'l7': ('deadpan', 'neutral'),
 'l8': ('rage', 'shock'),
 'l9': ('deadpan', 'neutral'),
 'l10': ('sad', 'neutral'),
 'l11': ('scheme', 'confused'),
 'l12': ('rage', 'shock'),
}
