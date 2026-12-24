# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức"}
LINES = [
 ('l1', 'minh', 'Mẹ kiếp... Đi bộ kiểu này đến Tây Thiên chắc lúc tới nơi, Như Lai đã nghỉ hưu lần thứ ba rồi.', 'Mẹ kiếp. Đi bộ kiểu này đến Tây Thiên, chắc lúc tới nơi, Như Lai đã nghỉ hưu lần thứ ba rồi.', 0.3),
 ('l2', 'minh', 'Người ta xuyên không làm hoàng đế, làm đại hiệp, làm thiếu gia.', None, 0.3),
 ('l3', 'minh', 'Còn mình xuyên không làm shipper giao kinh sách.', 'Còn mình xuyên không làm síp pơ giao kinh sách.', 0.3),
 ('l4', 'sys', 'Xin nhắc nhở chủ nhân: hành trình thỉnh kinh chưa chính thức bắt đầu.', None, 0.3),
 ('l5', 'minh', 'Tao biết!', None, 0.3),
 ('l6', 'sys', 'Vậy mà chủ nhân đã than phiền như nhân viên làm việc mười năm không tăng lương.', None, 0.4),
 ('l7', 'minh', 'Im đi con AI mất dạy!', 'Im đi con ây ai mất dạy!', 0.5),
 ('l8', 'minh', 'Ê! Nhân viên tiềm năng!', None, 0.5),
 ('l9', 'minh', 'Tôn Ngộ Không!', None, 0.4),
 ('l10', 'wukong', 'Lại là ngươi à?', None, 0.3),
 ('l11', 'minh', 'Chào buổi sáng! Hôm nay chúng ta tiếp tục buổi phỏng vấn.', None, 0.3),
 ('l12', 'wukong', 'Cút!', None, 0.3),
 ('l13', 'minh', 'Thái độ này là không chuyên nghiệp nhé.', None, 0.3),
 ('l14', 'wukong', 'Ta bị nhốt ở đây mấy trăm năm. Ngươi nghĩ ta đang làm nhân viên văn phòng chắc?', None, 0.5),
]
KIND = {
 'l1': ('sad', 'neutral'),
 'l2': ('sad', 'neutral'),
 'l3': ('rage', 'shock'),
 'l4': ('sys', 'neutral'),
 'l5': ('rage', 'shock'),
 'l6': ('sys', 'neutral'),
 'l7': ('rage', 'shock'),
 'l8': ('smug', 'confused'),
 'l9': ('rage', 'shock'),
 'l10': ('deadpan', 'neutral'),
 'l11': ('joy', 'neutral'),
 'l12': ('rage', 'shock'),
 'l13': ('confused', 'neutral'),
 'l14': ('rage', 'shock'),
}
