"""Emit episodes/ep01/sceneNN/lines.py from the compact specs below.  who: m=minh k=monk s=sys w=wukong y=mys"""
import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
W = {'m': 'minh', 'k': 'monk', 's': 'sys', 'w': 'wukong', 'y': 'mys'}
# id|who|kind|subtitle|spoken (optional)|pause (optional)
SPEC = {
'scene04': """
l1|m|scheme|Được rồi. Bình tĩnh. Tây Du Ký... tao biết cốt truyện. Trên đường có Ngộ Không, Bát Giới, Sa Tăng. Yêu quái thì đầy đường. Thiên Đình, Linh Sơn, đủ loại thần tiên...|Được rồi. Bình tĩnh. Tây Du Ký, tao biết cốt truyện. Trên đường có Ngộ Không, Bát Giới, Sa Tăng. Yêu quái thì đầy đường. Thiên Đình, Linh Sơn, đủ loại thần tiên.|.3
l2|m|joy|Khoan đã! Nếu tao biết trước cốt truyện thì tao có lợi thế thông tin!||.3
l3|m|scheme|Thứ nhất, không đi một mình. Thứ hai, tuyển nhân viên có năng lực. Thứ ba, kiếm tiền. Thứ tư, trang bị công nghệ. Thứ năm...|Thứ nhất, không đi một mình. Thứ hai, tuyển nhân viên có năng lực. Thứ ba, kiếm tiền. Thứ tư, trang bị công nghệ. Thứ năm.|.4
l4|m|smug|Thứ năm là làm cho cái đám thần tiên kia biết thế nào là quản trị hiện đại!||.4
l5|s|sys|Đề xuất: Ký chủ nên hoàn thành bước một trước khi nghĩ đến bước năm.||.3
l6|m|rage|Im! Tao đang lập chiến lược!||.3
l7|s|sys|Chiến lược hiện tại: Đứng dưới sân chùa, nói chuyện một mình.||.5
l8|m|rage|Mày cứ chờ đấy. Khi tao có quyền quản trị, việc đầu tiên tao làm là xóa mày.||.3
l9|s|sys|Ta sẽ ghi nhận lời đe dọa này vào hồ sơ tâm lý.||.4
l10|k|joy|Sư phụ! Ngựa đã chuẩn bị xong rồi ạ!||.3
l11|m|confused|Ngựa?||.2
l12|k|joy|Dạ!||.2
l13|m|confused|Ngựa có điều hòa không?||.3
l14|k|plead|Dạ... không.|Dạ, không.|.3
l15|m|confused|Có GPS?|Có gi pi ét?|.3
l16|k|plead|Dạ không.||.3
l17|m|confused|Có bảo hành?||.3
l18|k|plead|Dạ... ngựa khỏe lắm ạ!|Dạ, ngựa khỏe lắm ạ!|.6
l19|m|sad|Thế giới này đúng là chưa phát triển.||.3
""",
'scene05': """
l1|m|confused|Để xem... Ngũ Hành Sơn. Đúng rồi, chỗ này nhốt Tôn Ngộ Không.|Để xem. Ngũ Hành Sơn. Đúng rồi, chỗ này nhốt Tôn Ngộ Không.|.3
l2|m|scheme|Thằng này bị nhốt 500 năm. Chắc giờ tâm lý bất ổn, tính tình khó chịu, dễ nổi nóng...|Thằng này bị nhốt năm trăm năm. Chắc giờ tâm lý bất ổn, tính tình khó chịu, dễ nổi nóng.|.3
l3|s|sys|Đánh giá chính xác.||.3
l4|m|scheme|Nhưng sức mạnh thì khủng. Có nó làm vệ sĩ, tao đỡ phải tự đánh nhau.||.3
l5|s|sys|Đề xuất: Ký chủ nên xem xét lại cách dùng từ. Tôn Ngộ Không không phải nhân viên bảo vệ bình thường.||.3
l6|m|smug|Thì trưởng phòng an ninh.||.3
l7|s|sys|Khả năng cao hắn sẽ đập ký chủ trước khi nhận việc.||.4
l8|m|smug|Không sao. Tao có kỹ năng đàm phán.||.5
l9|w|rage|Này! Hòa thượng!||.3
l10|m|shock|Ai đấy?||.2
l11|w|rage|Nhìn xuống đây!||.4
l12|w|smug|Ngươi là hòa thượng đi ngang qua đây?||.3
l13|m|scheme|Ồ... đúng hàng thật rồi.|Ồ, đúng hàng thật rồi.|.3
l14|w|rage|Ngươi lẩm bẩm cái gì?||.3
l15|m|smug|Không có gì. Ta hỏi ngươi một câu. Ngươi có muốn ra ngoài không?||.3
l16|w|rage|Ha! Ngươi hỏi thừa! Ta bị nhốt ở đây 500 năm, ngươi nghĩ ta thích nằm phơi nắng chắc?!|Ha! Ngươi hỏi thừa! Ta bị nhốt ở đây năm trăm năm, ngươi nghĩ ta thích nằm phơi nắng chắc?|.3
l17|m|scheme|Thế ngươi có muốn đi theo ta không?||.3
l18|w|confused|Theo ngươi?||.3
l19|m|smug|Đúng. Ta đang xây dựng một đội ngũ chuyên nghiệp. Có mục tiêu, có chiến lược, có tương lai.||.3
l20|w|rage|Ta là Tề Thiên Đại Thánh! Ngươi muốn ta làm thuộc hạ?||.3
l21|m|smug|Thế ngươi muốn tiếp tục làm cục đá trang trí ở đây à?||.4
l22|w|rage|Ngươi có biết ta là ai không?!||.3
l23|m|smug|Biết. Tôn Ngộ Không. 72 phép biến hóa. Cân Đẩu Vân. Hỏa Nhãn Kim Tinh. Đại náo Thiên Cung. Bị Như Lai úp nguyên cái núi lên đầu.|Biết. Tôn Ngộ Không. Bảy mươi hai phép biến hóa. Cân Đẩu Vân. Hỏa Nhãn Kim Tinh. Đại náo Thiên Cung. Bị Như Lai úp nguyên cái núi lên đầu.|.4
l24|w|shock|Ngươi... sao ngươi biết?|Ngươi, sao ngươi biết?|.3
l25|m|scheme|Ta còn biết ngươi từng bị nhốt ở đây 500 năm. Đói thì không đói, nhưng chắc chán đến mức muốn tự đập đầu vào đá.|Ta còn biết ngươi từng bị nhốt ở đây năm trăm năm. Đói thì không đói, nhưng chắc chán đến mức muốn tự đập đầu vào đá.|.3
l26|w|confused|Ngươi rốt cuộc là ai?||.3
l27|m|smug|Ta là người có thể đưa ngươi ra khỏi đây.||.4
l28|w|confused|Ngươi có bản lĩnh đó?||.4
l29|m|sad|...Hiện tại thì chưa.|Hiện tại thì chưa.|.5
l30|w|deadpan|Vậy ngươi xuống núi chơi đi.||.3
l31|m|rage|Ê! Đừng có khinh thường nhà tuyển dụng!||.3
""",
'scene06': """
l1|m|smug|Được rồi. Trước tiên, ta cần hiểu năng lực của ngươi.||.3
l2|w|joy|Ta có 72 phép biến hóa, cân đẩu vân, hỏa nhãn kim tinh, thân thể bất hoại, sức mạnh vô song!|Ta có bảy mươi hai phép biến hóa, cân đẩu vân, hỏa nhãn kim tinh, thân thể bất hoại, sức mạnh vô song!|.3
l3|m|confused|Biết dùng máy tính không?||.3
l4|w|confused|Máy tính là cái gì?||.3
l5|m|confused|Biết dùng điện thoại không?||.3
l6|w|confused|Điện thoại?||.3
l7|m|confused|Biết dùng Internet không?|Biết dùng in tơ nét không?|.3
l8|w|rage|Ngươi đang nói tiếng người chứ?||.4
l9|m|deadpan|Thôi được. Kỹ năng chuyên môn tốt, kỹ năng công nghệ bằng không.||.3
l10|w|rage|Ngươi nói cái gì?||.3
l11|m|smug|Không có gì. Ta hỏi tiếp. Ngươi có biết làm việc nhóm không?||.3
l12|w|rage|Ta thích làm gì thì làm!||.3
l13|m|confused|Có biết nghe chỉ huy không?||.2
l14|w|rage|Không!||.2
l15|m|confused|Có biết kiềm chế cảm xúc không?||.2
l16|w|rage|Không!||.5
l17|m|sad|Đúng là tuyển được một thằng nhân viên giỏi chuyên môn nhưng thái độ có vấn đề.||.3
l18|w|rage|Ngươi đang xúc phạm ta đấy à?||.3
l19|m|smug|Không. Ta đang đánh giá năng lực.||.3
l20|w|rage|Ta có thể bóp chết ngươi chỉ bằng một tay!||.3
l21|m|panic|Rồi rồi! Bình tĩnh! Nhân viên giỏi không được phép đe dọa quản lý!||.3
l22|w|rage|Ta không phải nhân viên của ngươi!||.3
l23|m|smug|Chưa ký hợp đồng thì chưa phải.||.5
l24|w|deadpan|Ta hỏi ngươi. Vì sao ngươi muốn cứu ta?||.4
l25|m|deadpan|Vì ta cần một người đủ mạnh để bảo vệ ta.||.4
l26|m|sad|Ta không biết đánh nhau. Không có pháp lực. Không có vũ khí. Ta cũng chẳng biết thế giới này sẽ đối xử với ta thế nào.||.4
l27|m|deadpan|Nhưng ta biết một điều. Ngươi bị nhốt ở đây không phải vì ngươi yếu. Mà vì ngươi quá mạnh và không chịu cúi đầu.||.4
l28|m|joy|Ta không cần ngươi làm nô lệ. Ta cần một người đồng hành. Ngươi có sức mạnh, ta có đầu óc. Nếu hợp tác, có thể chúng ta sẽ làm được chuyện lớn.||.5
l29|w|deadpan|Ngươi nói nghe cũng có chút đạo lý.||.3
l30|w|deadpan|Nhưng ta không tin ngươi.||.3
l31|m|smug|Không sao. Niềm tin cần thời gian. Còn hợp đồng thì có thể ký ngay.||.5
l32|w|deadpan|Ngươi đúng là một tên hòa thượng kỳ quái.||.3
l33|m|smug|Cảm ơn. Ta xem đó là lời khen.||.4
l34|s|sys|Phát hiện mục tiêu có tiềm năng hợp tác.||.3
l35|m|plead|Mày có thể đừng hiển thị cái dòng cuối không?||.3
l36|s|sys|Đây là dữ liệu quan trọng.||.4
l37|w|confused|Ngươi đang nói chuyện với ai?||.3
l38|m|plead|À... cấp trên.|À, cấp trên.|.3
l39|w|confused|Ở đâu?||.3
l40|m|deadpan|Trong đầu ta.||.5
l41|w|deadpan|...Ta bắt đầu thấy ngươi có vấn đề thật rồi đấy.|Ta bắt đầu thấy ngươi có vấn đề thật rồi đấy.|.3
""",
'scene07': """
l1|s|sys|Bíp! Phát hiện nhiệm vụ ẩn!||.3
l2|m|confused|Basic Tech Pack? Trong đó có gì?|Bây sích tếch pách? Trong đó có gì?|.3
l3|s|sys|Vật phẩm hỗ trợ công nghệ cơ bản.||.3
l4|m|confused|Có điện thoại không?||.3
l5|s|sys|Không.||.2
l6|m|confused|Có laptop?|Có láp tóp?|.3
l7|s|sys|Không.||.2
l8|m|confused|Có súng?||.3
l9|s|sys|Không.||.3
l10|m|plead|Thế có cái gì?||.3
l11|s|sys|Thông tin sẽ được tiết lộ khi nhiệm vụ hoàn thành.||.4
l12|m|rage|Mày đúng là chuyên gia tạo cảm giác thất vọng.||.4
l13|m|smug|Được rồi. Ta hỏi ngươi lần cuối. Nếu ta cứu ngươi, ngươi có đồng ý đi cùng ta không?||.3
l14|w|rage|Ta sẽ không làm tay sai cho bất kỳ ai.||.3
l15|m|smug|Ta không cần tay sai. Ta cần đồng đội.||.3
l16|w|rage|Ta cũng không nhận lệnh của ngươi.||.3
l17|m|smug|Được. Ta sẽ không ra lệnh nếu ngươi không cần.||.3
l18|s|sys|Phát hiện ký chủ đang nói dối.||.4
l19|m|rage|Mày im ngay!||.3
l20|w|confused|Ngươi lại nói chuyện với ai đấy?||.3
l21|m|plead|Ta đang... cầu nguyện.|Ta đang, cầu nguyện.|.3
l22|w|confused|Ngươi cầu nguyện mà mặt như muốn giết người?||.3
l23|m|scheme|Ta cầu cho một số người biết điều.||.4
l24|w|joy|Ha! Hòa thượng, ta thấy ngươi thú vị đấy.||.3
l25|m|joy|Vậy là chúng ta có thể hợp tác?||.3
l26|w|deadpan|Chưa. Trước hết, ngươi phải đưa ta ra khỏi đây.||.4
l27|m|confused|...Đúng rồi. Có một vấn đề nhỏ.|Đúng rồi. Có một vấn đề nhỏ.|.3
l28|w|confused|Vấn đề gì?||.3
l29|m|plead|Ta không biết phá núi.||.5
l30|w|rage|VẬY NGƯƠI ĐẾN ĐÂY LÀM CÁI GÌ?!|Vậy ngươi đến đây làm cái gì?!|.3
l31|m|smug|Để tuyển dụng.||.4
l32|w|rage|ĐỒ HÒA THƯỢNG CHẾT TIỆT!!!|Đồ hòa thượng chết tiệt!|.2
l33|m|panic|Ê! Bình tĩnh! Chưa ký hợp đồng mà đã đòi đập quản lý rồi!||.2
l34|m|sad|...Mẹ kiếp. Nhân viên này có tính rủi ro quá cao.|Mẹ kiếp. Nhân viên này có tính rủi ro quá cao.|.3
""",
'scene08': """
l1|w|rage|Hòa thượng! Ngươi tên gì?||.3
l2|m|smug|Đường Tam Tạng.||.3
l3|w|confused|Đường Tam Tạng... Ta nhớ cái tên này.|Đường Tam Tạng. Ta nhớ cái tên này.|.3
l4|m|smug|Nhớ thì tốt. Sau này còn làm việc lâu dài.||.3
l5|w|rage|Ta vẫn chưa đồng ý đi theo ngươi!||.3
l6|m|smug|Không sao. Ta có thời gian.||.3
l7|m|smug|Ngày mai ta quay lại. Lần sau sẽ có phương án tốt hơn.||.3
l8|w|rage|Ngươi mà không quay lại, ta sẽ nhớ mặt ngươi!||.3
l9|m|joy|Yên tâm! Mặt này đẹp trai, dễ nhớ lắm!||.3
l10|w|rage|...Đẹp trai cái con khỉ!|Đẹp trai cái con khỉ!|.3
l11|m|joy|Ít nhất ngươi cũng biết nói thật!||.3
l12|y|sys|Cuối cùng... ngươi cũng đến.|Cuối cùng, ngươi cũng đến.|.3
l13|w|rage|Ê hòa thượng! Mai nhớ mang đồ ăn đến!||.3
l14|s|sys|Đề xuất: Đừng tuyển nhân viên khi chưa có ngân sách.||.3
""",
}
for sc, spec in SPEC.items():
    D = paths.SERIES_DIR/'episodes'/'ep01'/sc; (D/'audio'/'raw').mkdir(parents=True, exist_ok=True)
    lines, kind = [], {}
    for ln in spec.strip().splitlines():
        lid, w, k, sub, say, p = ln.split('|'); who = W[w]
        lines.append((lid, who, sub, say or None, float(p or .3))); kind[lid] = (k, 'neutral')
    # listener kinds: reaction of the other party (simple heuristics)
    L = [x[0] for x in lines]
    for i, lid in enumerate(L):
        nxt = lines[i+1] if i+1 < len(lines) else None
        sp_kind = kind[lid][0]; who = lines[i][1]
        react = {'rage': 'shock', 'smug': 'confused', 'scheme': 'confused', 'confused': 'neutral', 'joy': 'neutral', 'plead': 'neutral', 'panic': 'neutral', 'shock': 'neutral', 'sad': 'neutral', 'deadpan': 'neutral', 'sys': 'neutral'}[sp_kind]
        if who == 'wukong' and sp_kind == 'rage': react = 'shock'
        if who == 'minh' and sp_kind in ('smug', 'scheme'): react = 'rage' if sc in ('scene06', 'scene07') and i % 3 == 0 else 'confused'
        kind[lid] = (sp_kind, react)
    out = '# (id, speaker, subtitle text, spoken text or None, pause_after)\nVOICE = {"minh": "Adam bựa", "monk": "Xuân Vĩnh", "sys": "Minh Đức", "wukong": "Quang Sơn", "mys": "Thiền Tâm Đức"}\nLINES = [\n'
    for l in lines: out += f' {l!r},\n'
    out += ']\nKIND = {\n'
    for k, v in kind.items(): out += f' {k!r}: {v!r},\n'
    out += '}\n'
    (D/'lines.py').write_text(out, encoding='utf8'); print(sc, len(lines))
