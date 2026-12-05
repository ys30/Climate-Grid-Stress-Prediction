"""No simulated data promoted to empirical claims; synthetic contract tests."""
import unittest
from scripts.c2_e3_existing_retrospective_aggregate_audit import audit

def fixtures():
    ann=[];peak=[];event=[]
    for ba in ("AZPS","BPAT","CISO","SRP"):
        for t in ("peak","p95","mean"):
            ann.append(dict(ba=ba,target=t,n_test_years="3",
                  weather_model_MAE_wins="3",mean_calendar_baseline_test_MAE_MW="100.0",
                  mean_weather_augmented_test_MAE_MW="90.0",
                  weather_minus_baseline_MAE_MW="-10.0",
                  independently_blind="False",weather_geography_approved="False"))
        for variant in ("original","exclude_source_flagged_training_sensitivity"):
            for estimator in ("ridge","huber"):
                # SRP high-load disagreement is an event-cohort difference,
                # not a required annual pattern.
                peak.append(dict(ba=ba,training_variant=variant,estimator=estimator,
                        calendar_peak_MAE_MW="100",weather_peak_MAE_MW="90",
                        weather_minus_calendar_MAE_MW="-10",
                        blind_validation="False",weather_mask_approved="False"))
    for event_name,n,episodes in (("cold",95,31),("warm",130,33),("high_load",142,19)):
        for estimator in ("ridge","huber"):
            delta=10 if event_name=="high_load" and estimator=="ridge" else -10
            event.append(dict(ba="SRP",target="peak",estimator=estimator,event=event_name,
                       pooled_persistent_days=str(n),episodes=str(episodes),
                       calendar_MAE_MW="100",observed_weather_MAE_MW=str(100+delta),
                       weather_minus_calendar_MAE_MW=str(delta)))
    return ann,peak,event

class TestAggregateEvidence(unittest.TestCase):
    def test_valid_aggregate_source_structure(self):
        r=audit(*fixtures())
        self.assertEqual(r["srp_persistent_high_load_days"],142)
        self.assertFalse(r["outcome_underforecast_fraction_recomputed"])
    def test_annual_source_claim_is_not_blind(self):
        a,b,c=fixtures();a[0]["independently_blind"]="True"
        with self.assertRaisesRegex(ValueError,"operational"):audit(a,b,c)
    def test_same_annual_ridge_cross_file_identity(self):
        a,b,c=fixtures();b[0]["weather_minus_calendar_MAE_MW"]="-9"
        with self.assertRaisesRegex(ValueError,"identity"):audit(a,b,c)
    def test_event_cohort_difference_preserved(self):
        a,b,c=fixtures();c[-2]["weather_minus_calendar_MAE_MW"]="-10"
        with self.assertRaises(ValueError):audit(a,b,c)
    def test_duplicate_row_rejected(self):
        a,b,c=fixtures();a[1]=dict(a[0])
        with self.assertRaisesRegex(ValueError,"duplicate"):audit(a,b,c)
if __name__=="__main__":unittest.main()
