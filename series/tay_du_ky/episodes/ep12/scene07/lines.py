# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức", "bajie": "Thái Sơn", "villager": "Thanh Bình", "granny": "Ngọc Linh", "impboss": "Quốc Tuấn", "impscout": "Hải Đăng", "hacphong": "Đức Trí", "satang": "Minh Triết", "wboss": "Quốc Tuấn", "wimp": "Hải Đăng", "bachlong": "Adam", "cuuvi": "Quỳnh Anh", "nguu": "Quốc Tuấn", "honghai": "Xuân Vĩnh", "ngochoang": "Đức Trí", "quanam": "Mỹ Duyên", "thienvuong": "Quốc Tuấn", "longve": "Quốc Tuấn", "tbkt": "Phạm Tuyên", "tquan": "Hải Đăng", "hacnha": "Thiện Minh", "bachcot": "Ngọc Huyền", "impb": "Thanh Bình", "fakem": "Adam bựa", "r001": "Quốc Tuấn"}
LINES = [
 ('l1', 'nguu', 'Ta sẽ tạm dừng tính lãi. Nếu các ngươi tìm được Core Regulator, khoản nợ của Bát Giới sẽ được xóa.', None, 0.3),
 ('l2', 'bajie', 'Đại vương quả là người có tấm lòng rộng lượng!', None, 0.3),
 ('l3', 'nguu', 'Nhưng nếu thất bại, khoản nợ vẫn còn nguyên.', None, 0.3),
 ('l4', 'bajie', 'Có thể ghi thêm điều khoản giảm một nửa không?', None, 0.3),
 ('l5', 'nguu', 'Không.', None, 0.3),
 ('l6', 'minh', 'Ta nhận nhiệm vụ. Nhưng có ba điều kiện. Thứ nhất, cung cấp toàn bộ thông tin về lần mất thiết bị. Thứ hai, không ép dân chúng tham gia. Thứ ba, tìm được thiết bị thì phải kiểm tra an toàn trước khi khởi động lại.', None, 0.3),
 ('l7', 'nguu', 'Được.', None, 0.3),
 ('l8', 'bajie', 'Vậy ký hợp đồng nhé!', None, 0.3),
 ('l9', 'nguu', 'Ngươi vẫn thích giấy tờ như vậy à?', None, 0.3),
 ('l10', 'bajie', 'Kinh nghiệm xương máu. Không có hợp đồng là dễ mất tiền lắm.', None, 0.5),
 ('l11', 'nguu', 'Trước khi đi, ta tặng các ngươi một món quà. Một bản đồ vẽ tay vị trí các lãnh địa bị mất đồ.', None, 0.3),
 ('l12', 'bajie', 'Quà tặng! Có kèm phiếu giảm giá nợ không?', None, 0.3),
 ('l13', 'nguu', 'Không.', None, 0.3),
 ('l14', 'wukong', 'Lần nào ngươi cũng hỏi, lần nào hắn cũng từ chối.', None, 0.5),
]
KIND = {
 'l1': ('deadpan', 'neutral'),
 'l2': ('joy', 'neutral'),
 'l3': ('deadpan', 'neutral'),
 'l4': ('plead', 'neutral'),
 'l5': ('deadpan', 'neutral'),
 'l6': ('scheme', 'confused'),
 'l7': ('deadpan', 'neutral'),
 'l8': ('joy', 'neutral'),
 'l9': ('smug', 'confused'),
 'l10': ('smug', 'confused'),
 'l11': ('deadpan', 'neutral'),
 'l12': ('joy', 'neutral'),
 'l13': ('deadpan', 'neutral'),
 'l14': ('smug', 'confused'),
}
