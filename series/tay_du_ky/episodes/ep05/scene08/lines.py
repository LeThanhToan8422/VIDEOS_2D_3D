# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức", "bajie": "Thái Sơn", "villager": "Thanh Bình", "granny": "Ngọc Linh", "impboss": "Quốc Tuấn", "impscout": "Hải Đăng", "hacphong": "Đức Trí", "satang": "Minh Triết", "wboss": "Quốc Tuấn", "wimp": "Hải Đăng", "bachlong": "Adam", "longve": "Quốc Tuấn", "tbkt": "Phạm Tuyên", "tquan": "Hải Đăng"}
LINES = [
 ('l1', 'tquan', 'Bẩm! Đường Tam Tạng đã tập hợp đủ bốn người đồng hành.', None, 0.3),
 ('l2', 'tbkt', 'Bốn người?', None, 0.3),
 ('l3', 'tquan', 'Tôn Ngộ Không, Trư Bát Giới, Sa Ngộ Tĩnh và Tam Thái Tử Ngao Liệt.', None, 0.3),
 ('l4', 'tbkt', 'Ngao Liệt? Không phải nó đang bị Long Cung quản thúc sao?', None, 0.3),
 ('l5', 'tquan', 'Đã rời khỏi hồ Bạch Long. Hiện đang đi cùng Đường Tam Tạng.', None, 0.3),
 ('l6', 'tbkt', 'Tôn Ngộ Không được giải thoát sớm hơn dự kiến. Sa Ngộ Tĩnh cũng rời khỏi nơi ẩn náu. Tên hòa thượng này rốt cuộc đang làm cái gì vậy?', None, 0.3),
 ('l7', 'hacphong', 'Hắn đang thay đổi kịch bản.', None, 0.4),
 ('l8', 'tbkt', 'Ngươi là ai?', None, 0.5),
 ('l9', 'sys', 'Kết nối WESTWARD SYSTEM được phát hiện.', None, 0.5),
 ('l10', 'tbkt', 'Không ổn rồi...', None, 0.4),
 ('l11', 'sys', 'Người dùng. Chúng ta đang bị theo dõi.', None, 0.3),
 ('l12', 'minh', 'Ai?', None, 0.3),
 ('l13', 'sys', 'Chưa xác định.', None, 0.3),
 ('l14', 'minh', 'Mới đi được có vài bước mà đã có người soi. Đúng là đi làm thời nay cũng không yên.', None, 0.6),
]
KIND = {
 'l1': ('plead', 'neutral'),
 'l2': ('confused', 'neutral'),
 'l3': ('deadpan', 'neutral'),
 'l4': ('shock', 'neutral'),
 'l5': ('deadpan', 'neutral'),
 'l6': ('confused', 'neutral'),
 'l7': ('scheme', 'confused'),
 'l8': ('shock', 'neutral'),
 'l9': ('sys', 'neutral'),
 'l10': ('panic', 'neutral'),
 'l11': ('sys', 'neutral'),
 'l12': ('confused', 'neutral'),
 'l13': ('sys', 'neutral'),
 'l14': ('sad', 'neutral'),
}
