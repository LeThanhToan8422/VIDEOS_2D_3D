import pathlib, tempfile, unittest
from core import db, knowledge


class Lessons(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.con = db.connect(pathlib.Path(self.tmp.name)/'t.db')
        self.con.execute("INSERT INTO series VALUES('s','S','ACTIVE','t','t')")
        for n in (1, 2): self.con.execute("INSERT INTO episodes(episode_id, series_id, number, status, created_at, updated_at) VALUES(?,'s',?,'IN_PRODUCTION','t','t')", (f's:ep0{n}', n))

    def tearDown(self): self.con.close(); self.tmp.cleanup()

    def report(self, ep, items, when='2026-01-01', reviewer='qa.preview'):
        self.con.execute('INSERT INTO qa_reports VALUES(?,?,0,7,?,?,?,?)', (db.new_id(), ep, db.dumps({'loi': items}), reviewer, 'm', when))

    def test_classifies_real_review_sentences(self):
        for text, want in [('Ngựa trắng đứng chắn bảng chỉ đường, chữ "TÂY THIÊN" bị che gần hết', 'che_chu'), ('Robot bé xíu lơ lửng ở góc phải trời', 'lo_lung'),
                           ('Tay sư phụ kéo dài như sợi dây', 'bien_dang'), ('Bảy nhân vật chen chúc, tay giơ và đầu chồng lên nhau', 'dong_nguoi'),
                           ('Vạch xanh ủ rũ vẽ đè lên mũ quan, trông như lỗi lớp hình', 'lop_hinh'), ('Màu hơi nhạt', 'khac'), ('Đầu sư phụ che mất một phần đinh ba, ba người dồn sát', 'dong_nguoi'), ('Cây che mặt Bát Giới', 'che_mat')]:
            self.assertEqual(knowledge.classify({'mo_ta': text}), want, text)
        self.assertEqual(knowledge.classify({'mo_ta': 'gì đó', 'nhom': 'che_mat'}), 'che_mat')

    def test_one_episode_is_an_observation_two_is_repeated(self):
        crowd = {'mo_ta': 'đám đông chen chúc', 'muc_do': 'nhe', 'khung': 'scene01 #1'}
        self.report('s:ep01', [crowd])
        self.assertEqual((knowledge.ingest(self.con), knowledge.ingest(self.con)), (1, 0))
        self.assertEqual(knowledge.lessons(self.con)[0]['confidence'], 'quan sát'); self.assertEqual(knowledge.brief(self.con, 's'), '')
        self.report('s:ep02', [crowd]); knowledge.ingest(self.con)
        self.assertEqual(knowledge.lessons(self.con)[0]['confidence'], 'lặp lại'); self.assertIn('tối đa 5', knowledge.brief(self.con, 's'))

    def test_engine_faults_are_not_sent_to_the_writer(self):
        for ep in ('s:ep01', 's:ep02'): self.report(ep, [{'mo_ta': 'robot lơ lửng'}])
        knowledge.ingest(self.con)
        self.assertEqual((knowledge.brief(self.con, 's'), knowledge.lessons(self.con)[0]['owner']), ('', 'engine'))

    def test_fixed_stays_fixed_until_it_really_comes_back(self):
        self.report('s:ep01', [{'mo_ta': 'robot lơ lửng', 'khung': 'a'}]); knowledge.ingest(self.con)
        with self.assertRaises(ValueError): knowledge.resolve(self.con, 's', 'lo_lung', 'ceo', ' ')
        knowledge.resolve(self.con, 's', 'lo_lung', 'ceo', 'đặt robot xuống đất'); knowledge.ingest(self.con)
        self.assertEqual(knowledge.lessons(self.con), [])
        self.report('s:ep02', [{'mo_ta': 'robot lơ lửng', 'khung': 'b'}], when='2099-01-01'); knowledge.ingest(self.con)
        self.assertEqual(knowledge.lessons(self.con)[0]['times'], 2)


if __name__ == '__main__': unittest.main()
