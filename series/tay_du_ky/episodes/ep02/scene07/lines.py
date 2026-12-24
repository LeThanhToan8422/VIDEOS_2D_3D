# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức"}
LINES = [
 ('l1', 'sys', 'Cảnh báo! Quá trình chuyển đổi năng lượng bắt đầu. Chủ nhân không được rời tay khỏi vật dẫn.', None, 0.3),
 ('l2', 'minh', 'Biết rồi!', None, 0.3),
 ('l3', 'sys', 'Phản chấn dự kiến vượt ngưỡng chịu đựng của cơ thể hiện tại.', None, 0.3),
 ('l4', 'minh', 'Mày có thể động viên tao một câu không?!', None, 0.3),
 ('l5', 'sys', 'Chúc chủ nhân may mắn. Tỷ lệ sống sót đang được cập nhật.', None, 0.3),
 ('l6', 'minh', 'ĐỪNG CẬP NHẬT NỮA!', None, 0.6),
 ('l7', 'wukong', 'Aaaaa!', None, 0.8),
 ('l8', 'wukong', 'Tự do... Ha ha ha ha! Lão Tôn cuối cùng cũng ra được rồi!', None, 0.6),
 ('l9', 'wukong', 'Hòa thượng! Ngươi làm được rồi!', None, 0.4),
 ('l10', 'minh', 'Ừ... thành công... nhưng tao nghĩ xương sườn tao vừa nộp đơn nghỉ việc.', None, 0.4),
 ('l11', 'sys', 'Chúc mừng chủ nhân. Nhiệm vụ hoàn thành. Basic Tech Pack: đã nhận. Cộng một trăm điểm CP. Nhánh Tech cấp một: đã mở khóa.', 'Chúc mừng chủ nhân. Nhiệm vụ hoàn thành. Bây sích Tech Pack: đã nhận. Cộng một trăm điểm xê pê. Nhánh Tech cấp một: đã mở khóa.', 0.3),
 ('l12', 'minh', 'Cuối cùng cũng có vốn khởi nghiệp rồi!', None, 0.3),
 ('l13', 'sys', 'Lưu ý: vật phẩm cần nguyên liệu và thời gian chế tạo. Không thể sử dụng ngay lập tức.', None, 0.4),
 ('l14', 'minh', 'Mày có thể để tao vui được ba giây không?!', None, 0.5),
]
KIND = {
 'l1': ('sys', 'neutral'),
 'l2': ('panic', 'neutral'),
 'l3': ('sys', 'neutral'),
 'l4': ('panic', 'neutral'),
 'l5': ('sys', 'neutral'),
 'l6': ('panic', 'neutral'),
 'l7': ('rage', 'shock'),
 'l8': ('joy', 'neutral'),
 'l9': ('smug', 'confused'),
 'l10': ('dizzy', 'neutral'),
 'l11': ('sys', 'neutral'),
 'l12': ('joy', 'neutral'),
 'l13': ('sys', 'neutral'),
 'l14': ('rage', 'shock'),
}
