# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức", "bajie": "Thái Sơn", "villager": "Thanh Bình", "granny": "Ngọc Linh", "impboss": "Quốc Tuấn", "impscout": "Hải Đăng", "hacphong": "Đức Trí", "satang": "Minh Triết", "wboss": "Quốc Tuấn", "wimp": "Hải Đăng", "bachlong": "Adam", "cuuvi": "Quỳnh Anh", "longve": "Quốc Tuấn", "tbkt": "Phạm Tuyên", "tquan": "Hải Đăng", "hacnha": "Thiện Minh", "bachcot": "Ngọc Huyền", "impb": "Thanh Bình", "fakem": "Adam bựa", "r001": "Quốc Tuấn"}
LINES = [
 ('l1', 'bajie', 'Nếu công ty đóng cửa thì tiền của ta sao?', None, 0.3),
 ('l2', 'minh', 'Nếu ngươi còn hỏi tiền, ta sẽ cho ngươi làm kế toán cả đời.', None, 0.3),
 ('l3', 'bajie', 'Thôi, con xin tập trung.', None, 0.3),
 ('l4', 'sys', 'Nguồn phát chính không nằm trong cửa hàng. Tín hiệu đang được chuyển tiếp từ mái nhà phía đông, cách đây khoảng một trăm hai mươi bước chân.', None, 0.3),
 ('l5', 'wukong', 'Có người! Đứng lại!', None, 0.3),
 ('l6', 'bajie', 'Ngươi phá hoại doanh nghiệp của ta!', None, 0.3),
 ('l7', 'wukong', 'Đi đâu?', None, 0.3),
 ('l8', 'minh', 'Đây là bộ khuếch đại tín hiệu. Có người đã dùng nó để giả lập nguồn năng lượng lớn hơn thực tế.', None, 0.3),
 ('l9', 'bajie', 'Ai thuê ngươi?', None, 0.3),
 ('l10', 'impb', 'Các ngươi nghĩ mình đang bán đồ chơi à? Những thiết bị này có thể thay đổi cách các thế lực theo dõi lãnh địa của nhau.', None, 0.3),
 ('l11', 'wukong', 'Lại chạy mất!', None, 0.3),
 ('l12', 'bajie', 'Không sao. Ít nhất hắn chưa lấy tiền của ta.', None, 0.5),
]
KIND = {
 'l1': ('plead', 'neutral'),
 'l2': ('rage', 'shock'),
 'l3': ('panic', 'neutral'),
 'l4': ('sys', 'neutral'),
 'l5': ('joy', 'neutral'),
 'l6': ('rage', 'shock'),
 'l7': ('smug', 'confused'),
 'l8': ('joy', 'neutral'),
 'l9': ('rage', 'shock'),
 'l10': ('smug', 'confused'),
 'l11': ('rage', 'shock'),
 'l12': ('deadpan', 'neutral'),
}
