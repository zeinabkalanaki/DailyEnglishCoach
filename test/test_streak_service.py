import unittest
from datetime import date, timedelta
from src.services.streak_service import calculate_streak
class Tests(unittest.TestCase):
    def test_cases(self):
        t = date(2026,12,1)
        for offsets, expected in [([], (0,0,0)), ([0,0,-1],(2,2,2)), ([-1,-2],(2,2,2)), ([-2,-3],(0,2,2)), ([0,-2,-3,1],(1,2,3))]:
            with self.subTest(offsets=offsets):
                s=calculate_streak([t+timedelta(days=x) for x in offsets],t)
                self.assertEqual((s.current,s.longest,s.active_days),expected)
if __name__ == '__main__': unittest.main()
