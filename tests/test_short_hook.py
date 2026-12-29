"""Short phải hiện chữ móc to (tối đa 5 từ) trong 2 giây đầu"""
import sys, unittest
from core import watch

TOOLS = watch.ROOT/'series'/'tay_du_ky'/'tools'
sys.path.append(str(TOOLS))
import epsplit


class ShortHook(unittest.TestCase):
    def test_at_most_five_words(self):
        self.assertEqual(epsplit.hook_words('Bà cụ đáng ngờ và cú lừa'), 'BÀ CỤ ĐÁNG NGỜ VÀ')
        self.assertEqual(epsplit.hook_words('đòi lương!'), 'ĐÒI LƯƠNG!')
        self.assertEqual(epsplit.HOOK_S, 2.0)

    def test_finalize_overlays_hook_on_shorts(self):
        src = (TOOLS/'finalize_ep.py').read_text('utf-8')     # script chạy ngay khi import nên đọc mã
        self.assertIn("overlay=enable='lt(t,{HOOK_S})'", src)
        self.assertIn("'-i', str(hook), '-filter_complex', vf", src)
        self.assertIn('hook_words(', src)


if __name__ == '__main__':
    unittest.main()
