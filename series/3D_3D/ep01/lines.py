# Lời kể tập 1 (3D_3D, video dài ngang). Người xem là nhân vật chính, xưng "bạn". Mỗi phần tử = (mã cảnh, câu đọc).
TITLE = 'Nếu mỗi lần nói dối, bạn NHẸ đi 1 kg?'
THUMB = ('NÓI DỐI', '= BAY!')
SCRIPT = [
    # mở đầu: hậu quả lớn nhất trước
    ('den',     'Bạn đang bám vào cột đèn, hai chân chổng lên trời.'),
    ('den2',    'Mẹ bạn đứng dưới, tay cầm chiếc dép, và bà đang rất muốn kéo bạn xuống.'),
    ('quaylai', 'Muốn biết vì sao ra nông nỗi này, ta phải quay lại một tuần trước.'),
    ('hoc',     'Tối hôm đó, mẹ hỏi: Bài tập làm xong chưa?'),
    ('hoc2',    'Bạn đang chơi điện tử. Bạn đáp, không thèm ngẩng đầu: Con làm xong rồi.'),
    ('hoc3', 'Thật ra quyển vở còn chưa mở. Bạn nghĩ: một câu nhỏ xíu thế này thì ai mà biết.'),
    # ngày 1
    ('can',     'Sáng hôm sau, bạn bước lên cân và thấy mình nhẹ đi đúng một ký.'),
    ('mung',    'Bạn mừng lắm. Cả tháng ăn kiêng không xuống được lạng nào, ngủ một đêm đã mất một ký.'),
    ('rang',    'Mẹ hỏi: Đánh răng chưa? Bạn đáp: Rồi ạ.'),
    ('rang2',   'Cái cân kêu tít một tiếng. Lại mất thêm một ký.'),
    ('rang3', 'Đến trưa, bạn đã nhẹ đi bốn ký, vì riêng món rau bạn đã khen ngon hai lần.'),
    ('lop',     'Đến lớp, cô giáo hỏi vở đâu. Bạn bảo: Em để quên ở nhà.'),
    ('lop2',    'Bước chân bạn bỗng nảy tưng tưng, như có lò xo gắn dưới dép.'),
    ('hieu',    'Lúc đó bạn mới hiểu. Mỗi câu nói dối làm bạn nhẹ đi một ký.'),
    ('hieu2',   'Còn nói thật thì chẳng có gì xảy ra cả. Nên bạn thấy nói thật hơi phí.'),
    # lợi dụng
    ('nhay',    'Giờ thể dục, bạn kêu đau chân. Rồi bạn nhảy cao hơn cả đội tuyển của trường.'),
    ('thay',    'Thầy trợn mắt hỏi bí quyết. Bạn bảo: Ngày nào em cũng tập.'),
    ('thay2',   'Thêm một ký bay mất, và thầy ghi tên bạn vào đội bóng rổ.'),
    ('ro',      'Một tuần sau, bạn úp rổ bằng một chân.'),
    ('san',     'Hai tuần sau, bạn nhảy một phát qua cả sân trường.'),
    ('san2', 'Đội bạn thắng liền mười trận. Đối thủ xin trọng tài cân bạn trước khi đấu.'),
    ('fan',     'Cả trường gọi bạn là Người Không Trọng Lượng. Bạn khoe chữ ký khắp nơi.'),
    ('fan2',    'Có đứa hỏi bạn có kiêu không. Bạn đáp: Tớ khiêm tốn lắm. Thêm một ký nữa.'),
    # rắc rối
    ('quat',    'Rắc rối đầu tiên là cái quạt trần. Bạn hắt hơi một cái, và bay thẳng lên đó.'),
    ('quat2',   'Cả lớp ngồi học. Riêng bạn quay vòng vòng trên đầu cô giáo.'),
    ('gio',     'Rắc rối thứ hai là gió.'),
    ('gio2',    'Chiều hôm đó, một cơn gió thổi bạn từ cổng trường sang tận hàng bún.'),
    ('gio3',    'Cô bán bún chỉ hỏi một câu: Ăn tại đây hay mang về?'),
    ('da',      'Từ đó, bạn phải nhét đá vào cặp để khỏi bay.'),
    ('da2',     'Mẹ hỏi: Cặp gì mà nặng thế? Bạn đáp: Sách ạ. Thế là phải nhét thêm một cục.'),
    ('meo',     'Cái cặp nặng dần, còn bạn thì nhẹ dần. Giờ bạn chỉ nặng bằng con mèo nhà hàng xóm.'),
    ('meo2', 'Con mèo leo lên cân ngồi cạnh bạn, và nó thắng.'),
    # thử nói thật
    ('quyet',   'Bạn quyết định từ nay chỉ nói thật.'),
    ('canh',    'Bữa tối, mẹ hỏi canh ngon không. Bạn nói thật: Hơi mặn ạ.'),
    ('canh2',   'Mẹ nhìn bạn. Bố nhìn bạn. Đến con mèo cũng nhìn bạn.'),
    ('toc',     'Bố hỏi: Tóc mới của bố đẹp không? Bạn nói thật: Giống cái chổi.'),
    ('phat',    'Bạn bị phạt rửa bát ba ngày. Mà cân nặng thì không lên được gam nào.'),
    ('phat2', 'Cả nhà không ai nói chuyện với bạn. Đến con mèo cũng quay lưng.'),
    ('ngon',    'Đến bữa thứ ba, bạn hiểu vì sao người lớn hay nói: Ừ, ngon lắm.'),
    # cao trào
    ('sinhnhat','Rồi đến sinh nhật con Na, bạn thân nhất của bạn.'),
    ('tranh',   'Nó đỏ mặt, chìa ra một bức tranh. Nó đã vẽ bạn suốt một tháng trời.'),
    ('mui',     'Trong tranh, bạn có cái mũi to bằng củ khoai.'),
    ('hoi',     'Nó hỏi nhỏ: Đẹp không?'),
    ('haiky',   'Lúc này bạn chỉ còn hai ký. Nói dối thêm hai câu là bay mất, không ai kéo lại được.'),
    ('nghi',    'Bạn nhìn cái mũi. Bạn nhìn nó. Bạn nhìn bàn tay nó còn dính đầy màu.'),
    ('dep',     'Và bạn nói: Đẹp. Đẹp nhất luôn.'),
    ('yen',     'Cái cân không kêu. Bạn không nhẹ đi tí nào.'),
    ('yen2',    'Vì câu đó là thật. Đó là thứ đẹp nhất từng có người làm cho bạn.'),
    # kết
    ('nang',    'Từ hôm ấy, mỗi lần nói được một điều vừa thật vừa tử tế, bạn nặng lại một ít.'),
    ('nang2',   'Canh mẹ nấu hơi mặn, nhưng con thấy mẹ đứng bếp cả tiếng rồi. Cộng nửa ký.'),
    ('nang3', 'Tóc bố hơi lạ, nhưng nhìn bố vui là con thích. Cộng nửa ký nữa.'),
    ('nang4', 'Hóa ra nói thật không khó. Khó là tìm ra điều thật đáng để nói.'),
    ('dat',     'Ba tháng sau, hai chân bạn chạm đất.'),
    ('cuoi',    'Đúng lúc đó, mẹ hỏi: Bài tập làm xong chưa?'),
    ('cuoi2',   'Bạn nhìn cái quạt trần một lúc rất lâu. Rồi bạn lặng lẽ mở vở ra.'),
]
LINES = [s for _, s in SCRIPT]
