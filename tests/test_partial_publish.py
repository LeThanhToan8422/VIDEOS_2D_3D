"""một nền tảng lỗi không làm nền tảng đã thành công bị gửi lại"""
from tests.test_publishing import IT, T0, Deliver, Platform
from core.publishing import engine


class Partial(Deliver):
    def test_failed_platform_does_not_resend_the_others(self):
        good, bad = Platform(), Platform('rejected'); bad.name = 'facebook'
        for _ in range(3):
            self.st = self.se.state() or self.st
            for ad in (good, bad): engine.deliver(ad, IT, self.se, self.st, T0, lambda: None, now=T0)
        self.assertEqual((good.sends, bad.sends), (1, 3))


del Deliver
