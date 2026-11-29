"""Synthetic tests for prior-year seasonal common-support matching CLI."""
import unittest
from datetime import date
from scripts.c2_e2_season_window_diagnostic import calendar_ok,assignment,analyze

def event(day,peak=100,ba="CISO",episode="ep"):
    return {'ba':ba,'date':day,'peak':peak,'ape':2.0,'episode':episode}
def control(day,peak=100,ba="CISO"):
    return {'ba':ba,'date':day,'peak':peak,'ape':1.0,'episode':''}

class TestSeasonalWindow(unittest.TestCase):
    def test_circular_adjacent_month(self):
        self.assertTrue(calendar_ok(date(2024,1,9),date(2023,12,9),"adjacent_month","any_day"))
        self.assertFalse(calendar_ok(date(2024,1,9),date(2023,11,9),"adjacent_month","any_day"))
    def test_quarter_not_identical_to_adjacent_month(self):
        self.assertFalse(calendar_ok(date(2024,3,3),date(2023,4,3),"calendar_quarter","any_day"))
        self.assertTrue(calendar_ok(date(2024,1,3),date(2023,3,3),"calendar_quarter","any_day"))
    def test_weekday(self):
        self.assertTrue(calendar_ok(date(2024,7,1),date(2023,7,3),"same_month","exact_weekday"))
        self.assertFalse(calendar_ok(date(2024,7,1),date(2023,7,4),"same_month","exact_weekday"))
    def test_no_reuse_and_no_support_are_distinct(self):
        events=[event(date(2024,7,1)),event(date(2024,7,2))]
        controls=[control(date(2023,7,3))]
        candidates,matches=assignment(events,controls,"same_month","any_day",.10)
        self.assertEqual(candidates,[1,1])
        self.assertEqual(len(matches),1)
        self.assertEqual(len(set(matches.values())),1)
        candidates,matches=assignment([events[0]],[control(date(2023,7,3),140)],"same_month","any_day",.10)
        self.assertEqual(candidates,[0])
        self.assertFalse(matches)
    def test_original_denominator_kept(self):
        summary,days=analyze([event(date(2024,7,1)),event(date(2024,7,2))],
                             [control(date(2023,7,3))],calipers=(.10,))
        for r in summary:
            self.assertEqual(r['original_event_days'],2)
            self.assertEqual(r['matched_days']+r['no_candidate']+r['control_competition'],2)
        self.assertEqual(len(days),18)
    def test_multiple_calendar_windows_monotone_for_fixed_rules(self):
        es=[event(date(2024,7,1)),event(date(2024,7,2))]
        cs=[control(date(2023,6,5)),control(date(2023,7,3))]
        summary,_=analyze(es,cs,calipers=(.10,))
        index={(r['window'],r['weekday_rule']):r for r in summary}
        for rule in ("any_day","weektype","exact_weekday"):
            self.assertLessEqual(index["same_month",rule]['matched_days'],
                                 index["adjacent_month",rule]['matched_days'])
if __name__=="__main__":unittest.main()
