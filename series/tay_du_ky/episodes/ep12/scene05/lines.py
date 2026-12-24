# (id, speaker, subtitle text, spoken text or None, pause_after)
VOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức", "bajie": "Thái Sơn", "villager": "Thanh Bình", "granny": "Ngọc Linh", "impboss": "Quốc Tuấn", "impscout": "Hải Đăng", "hacphong": "Đức Trí", "satang": "Minh Triết", "wboss": "Quốc Tuấn", "wimp": "Hải Đăng", "bachlong": "Adam", "cuuvi": "Quỳnh Anh", "nguu": "Quốc Tuấn", "honghai": "Xuân Vĩnh", "ngochoang": "Đức Trí", "quanam": "Mỹ Duyên", "thienvuong": "Quốc Tuấn", "longve": "Quốc Tuấn", "tbkt": "Phạm Tuyên", "tquan": "Hải Đăng", "hacnha": "Thiện Minh", "bachcot": "Ngọc Huyền", "impb": "Thanh Bình", "fakem": "Adam bựa", "r001": "Quốc Tuấn"}
LINES = [
 ('l1', 'nguu', 'Nhiều năm trước, linh mạch ở núi Tích Lôi bắt đầu suy yếu. Ta tìm được một thiết bị cổ đại có thể điều tiết năng lượng. Nhưng sau một thời gian, thiết bị bị lấy mất.', None, 0.3),
 ('l2', 'minh', 'Ngươi nghi ai lấy?', None, 0.3),
 ('l3', 'nguu', 'Hắc Phong.', None, 0.3),
 ('l4', 'minh', 'Yêu vương thu thập pháp bảo?', None, 0.3),
 ('l5', 'nguu', 'Hắn đang gom những thiết bị cổ đại. Không chỉ riêng ta. Nhiều lãnh địa khác cũng bị mất vật phẩm.', None, 0.3),
 ('l6', 'minh', 'Tại sao không tự đi lấy lại?', None, 0.3),
 ('l7', 'nguu', 'Vì ta không thể bỏ lãnh địa. Nếu ta rời đi, yêu binh và dân chúng ở đây sẽ gặp nguy hiểm.', None, 0.3),
 ('l8', 'minh', 'Vậy món nợ của Bát Giới chỉ là cái cớ để kéo chúng ta đến đây?', None, 0.3),
 ('l9', 'nguu', 'Ta muốn biết các ngươi có đáng tin hay không. Ta không giao chuyện này cho kẻ chỉ biết nhận tiền.', None, 0.3),
 ('l10', 'minh', 'Vậy ngươi tìm đúng người rồi. Ta cũng không thích làm việc miễn phí.', None, 0.5),
 ('l11', 'bajie', 'Đại vương, tìm lại thiết bị xong thì mời ta bữa cơm nhé? Ta đói quá.', None, 0.3),
 ('l12', 'nguu', 'Ta mời. Nhưng cộng vào nợ.', None, 0.3),
 ('l13', 'bajie', 'Cái gì cũng cộng vào nợ!', None, 0.5),
]
KIND = {
 'l1': ('sad', 'neutral'),
 'l2': ('confused', 'neutral'),
 'l3': ('rage', 'shock'),
 'l4': ('confused', 'neutral'),
 'l5': ('deadpan', 'neutral'),
 'l6': ('confused', 'neutral'),
 'l7': ('sad', 'neutral'),
 'l8': ('deadpan', 'neutral'),
 'l9': ('deadpan', 'neutral'),
 'l10': ('smug', 'rage'),
 'l11': ('plead', 'neutral'),
 'l12': ('deadpan', 'neutral'),
 'l13': ('panic', 'neutral'),
}
