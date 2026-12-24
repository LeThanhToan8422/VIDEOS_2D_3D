# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức", "bajie": "Thái Sơn", "villager": "Thanh Bình", "granny": "Ngọc Linh", "impboss": "Quốc Tuấn", "impscout": "Hải Đăng", "hacphong": "Đức Trí", "satang": "Minh Triết", "wboss": "Quốc Tuấn", "wimp": "Hải Đăng"}
LINES = [
 ('l1', 'wimp', 'Đại nhân... Sa Ngộ Tĩnh đã rời khỏi bờ sông.', None, 0.3),
 ('l2', 'hacphong', 'Hắn đi cùng Đường Tam Tạng?', None, 0.3),
 ('l3', 'wimp', 'Vâng.', None, 0.6),
 ('l6', 'wimp', 'Đại nhân, chúng ta có nên đuổi theo họ không?', None, 0.3),
 ('l7', 'hacphong', 'Chưa. Hãy để họ đi tiếp. Chiếc hộp sẽ chỉ đường.', None, 0.5),
 ('l4', 'hacphong', 'Bốn người đã bắt đầu tập hợp.', None, 0.5),
 ('l5', 'sys', 'Cảnh báo: phát hiện ký ức bị phong ấn.', None, 0.8),
]
KIND = {
 'l1': ('plead', 'neutral'),
 'l2': ('deadpan', 'neutral'),
 'l3': ('plead', 'neutral'),
 'l6': ('plead', 'neutral'),
 'l7': ('scheme', 'confused'),
 'l4': ('scheme', 'confused'),
 'l5': ('sys', 'neutral'),
}
