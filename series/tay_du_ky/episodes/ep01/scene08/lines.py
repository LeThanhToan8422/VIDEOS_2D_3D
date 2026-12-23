# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức"}
LINES = [
 ('l1', 'wukong', 'Hòa thượng! Ngươi tên gì?', None, 0.3),
 ('l2', 'minh', 'Đường Tam Tạng.', None, 0.3),
 ('l3', 'wukong', 'Đường Tam Tạng... Ta nhớ cái tên này.', 'Đường Tam Tạng. Ta nhớ cái tên này.', 0.3),
 ('l4', 'minh', 'Nhớ thì tốt. Sau này còn làm việc lâu dài.', None, 0.3),
 ('l5', 'wukong', 'Ta vẫn chưa đồng ý đi theo ngươi!', None, 0.3),
 ('l6', 'minh', 'Không sao. Ta có thời gian.', None, 0.3),
 ('l7', 'minh', 'Ngày mai ta quay lại. Lần sau sẽ có phương án tốt hơn.', None, 0.3),
 ('l8', 'wukong', 'Ngươi mà không quay lại, ta sẽ nhớ mặt ngươi!', None, 0.3),
 ('l9', 'minh', 'Yên tâm! Mặt này đẹp trai, dễ nhớ lắm!', None, 0.3),
 ('l10', 'wukong', '...Đẹp trai cái con khỉ!', 'Đẹp trai cái con khỉ!', 0.3),
 ('l11', 'minh', 'Ít nhất ngươi cũng biết nói thật!', None, 0.3),
 ('l12', 'mys', 'Cuối cùng... ngươi cũng đến.', 'Cuối cùng, ngươi cũng đến.', 0.3),
 ('l13', 'wukong', 'Ê hòa thượng! Mai nhớ mang đồ ăn đến!', None, 0.3),
 ('l14', 'sys', 'Đề xuất: Đừng tuyển nhân viên khi chưa có ngân sách.', None, 0.3),
]
KIND = {
 'l1': ('rage', 'shock'),
 'l2': ('smug', 'confused'),
 'l3': ('confused', 'neutral'),
 'l4': ('smug', 'confused'),
 'l5': ('rage', 'shock'),
 'l6': ('smug', 'confused'),
 'l7': ('smug', 'confused'),
 'l8': ('rage', 'shock'),
 'l9': ('joy', 'neutral'),
 'l10': ('rage', 'shock'),
 'l11': ('joy', 'neutral'),
 'l12': ('sys', 'neutral'),
 'l13': ('rage', 'shock'),
 'l14': ('sys', 'neutral'),
}
