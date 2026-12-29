import json, pathlib, tempfile, unittest
from core import autostart, contract, db, decisions, strategy


class Strategy(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.root = pathlib.Path(self.tmp.name); self.con = db.connect(self.root/'c.db')

    def tearDown(self): self.con.close(); self.tmp.cleanup()

    def reply(self, **extra):
        d = {k: t() for k, t in contract.FIELDS.items()}; d.update(status='COMPLETED', summary='tóm tắt', recommendations=['a'], **extra)
        return lambda prompt: 'đây:\n' + json.dumps(d, ensure_ascii=False)

    def test_recorded_once_per_week(self):
        self.assertEqual(strategy.run(self.con, self.root, self.reply(), 'w1')['summary'], 'tóm tắt')
        self.assertIsNone(strategy.run(self.con, self.root, self.reply(), 'w1'))
        self.assertEqual(len(decisions.recent(self.con)), 1)

    def test_bad_output_is_not_recorded(self):
        for ask in (self.reply(extra='x'), lambda p: 'không biết'):
            with self.assertRaises(contract.Invalid): strategy.run(self.con, self.root, ask, 'w2')
        self.assertEqual(decisions.recent(self.con), [])

    def test_autostart_only_removes_its_own_file(self):
        self.assertFalse(autostart.status(self.root))
        autostart.on(self.root); self.assertTrue(autostart.status(self.root)); self.assertTrue(autostart.off(self.root))
        (self.root/autostart.NAME).write_text('file của người khác', 'utf-8'); self.assertFalse(autostart.off(self.root)); self.assertTrue(autostart.status(self.root))


if __name__ == '__main__':
    unittest.main()
