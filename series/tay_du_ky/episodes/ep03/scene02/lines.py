# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức", "bajie": "Thái Sơn", "villager": "Thanh Bình", "granny": "Ngọc Linh", "impboss": "Quốc Tuấn", "impscout": "Hải Đăng", "hacphong": "Đức Trí"}
LINES = [
 ('l1', 'villager', 'Trư gia, hôm nay ngài có định giúp chúng tôi sửa lại hàng rào không?', None, 0.3),
 ('l2', 'bajie', 'Có chứ.', None, 0.3),
 ('l3', 'villager', 'Thật sao?', None, 0.3),
 ('l4', 'bajie', 'Nhưng không phải hôm nay.', None, 0.3),
 ('l5', 'villager', 'Vậy ngày mai?', None, 0.3),
 ('l6', 'bajie', 'Ngày mai ta còn phải suy nghĩ xem có nên làm hôm nay không.', None, 0.5),
 ('l7', 'bajie', 'Làm việc là để kiếm tiền. Kiếm tiền là để mua thức ăn. Có thức ăn rồi thì việc gì phải làm?', None, 0.4),
 ('l8', 'bajie', 'Nhân sinh... thật đơn giản.', 'Nhân sinh, thật đơn giản.', 0.6),
 ('l9', 'bajie', 'Hết rồi?', None, 0.4),
 ('l10', 'bajie', 'Không được! Đây là khủng hoảng lương thực cấp độ nghiêm trọng!', None, 0.4),
 ('l11', 'bajie', 'Phía đông, có mùi bánh hấp. Phía nam, có mùi thịt quay. Phía tây...', None, 0.4),
 ('l12', 'bajie', 'Có người đang cầm túi tiền!', None, 0.5),
]
KIND = {
 'l1': ('plead', 'neutral'),
 'l2': ('deadpan', 'neutral'),
 'l3': ('joy', 'neutral'),
 'l4': ('smug', 'confused'),
 'l5': ('plead', 'neutral'),
 'l6': ('smug', 'confused'),
 'l7': ('smug', 'confused'),
 'l8': ('joy', 'neutral'),
 'l9': ('shock', 'neutral'),
 'l10': ('panic', 'neutral'),
 'l11': ('scheme', 'confused'),
 'l12': ('joy', 'neutral'),
}
