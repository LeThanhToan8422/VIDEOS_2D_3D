# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức", "bajie": "Thái Sơn", "villager": "Thanh Bình", "granny": "Ngọc Linh", "impboss": "Quốc Tuấn", "impscout": "Hải Đăng", "hacphong": "Đức Trí", "satang": "Minh Triết", "wboss": "Quốc Tuấn", "wimp": "Hải Đăng", "bachlong": "Adam", "cuuvi": "Quỳnh Anh", "ngochoang": "Đức Trí", "quanam": "Mỹ Duyên", "thienvuong": "Quốc Tuấn", "longve": "Quốc Tuấn", "tbkt": "Phạm Tuyên", "tquan": "Hải Đăng", "hacnha": "Thiện Minh", "bachcot": "Ngọc Huyền", "impb": "Thanh Bình", "fakem": "Adam bựa", "r001": "Quốc Tuấn"}
LINES = [
 ('l1', 'impscout', 'Trư Tổng! Có thư gửi ngài!', None, 0.3),
 ('l2', 'bajie', 'Đơn hàng mới à? Đưa đây!', None, 0.3),
 ('l3', 'bajie', 'Sao lại có chữ Thiên Đình?', None, 0.3),
 ('l4', 'wukong', 'Chắc họ muốn đặt hàng.', None, 0.3),
 ('l5', 'bachlong', 'Thiên Đình mà mua hàng của ngươi? Chắc họ muốn mua cả công ty để đóng cửa.', None, 0.3),
 ('l6', 'sys', 'Giấy triệu tập số bốn trăm lẻ bốn, Thiên Đình. Đối tượng: Đường Tam Tạng và đồng hành. Thời hạn có mặt: trong vòng ba ngày.', 'Giấy triệu tập số bốn không bốn, Thiên Đình. Đối tượng: Đường Tam Tạng và đồng hành. Thời hạn có mặt: trong vòng ba ngày.', 0.3),
 ('l7', 'minh', 'Lý do: tự ý giải phóng Ngộ Không, tập hợp đối tượng bất thường, dùng công nghệ chưa đăng ký.', None, 0.3),
 ('l8', 'bajie', 'Số bốn không bốn? Không tìm thấy người chịu trách nhiệm à?', None, 0.3),
 ('l9', 'sys', 'Mã lỗi bốn không bốn thường có nghĩa là không tìm thấy tài nguyên.', None, 0.3),
 ('l10', 'wukong', 'Ta thấy hợp với cái bộ máy này đấy.', None, 0.3),
 ('l11', 'bajie', 'Sư phụ, chúng ta có thể xin hoãn không?', None, 0.3),
 ('l12', 'minh', 'Đây không phải lịch họp công ty.', None, 0.3),
 ('l13', 'bajie', 'Thế có được thanh toán chi phí đi lại không?', None, 0.5),
]
KIND = {
 'l1': ('panic', 'neutral'),
 'l2': ('joy', 'neutral'),
 'l3': ('panic', 'neutral'),
 'l4': ('smug', 'confused'),
 'l5': ('smug', 'confused'),
 'l6': ('sys', 'neutral'),
 'l7': ('panic', 'neutral'),
 'l8': ('panic', 'neutral'),
 'l9': ('sys', 'neutral'),
 'l10': ('smug', 'confused'),
 'l11': ('plead', 'neutral'),
 'l12': ('deadpan', 'neutral'),
 'l13': ('plead', 'neutral'),
}
