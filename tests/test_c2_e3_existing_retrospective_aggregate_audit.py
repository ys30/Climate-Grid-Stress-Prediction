"""No simulated data promoted to empirical claims; synthetic contract tests."""
import unittest
from pathlib import Path
from scripts.c2_e3_existing_retrospective_aggregate_audit import audit,read,ANNUAL,PEAK,PERSIST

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
                        weather_wins_of_3="3",
                        blind_validation="False",weather_mask_approved="False"))
    for event_name,n,episodes in (("cold",95,31),("warm",130,33),("high_load",142,19)):
        for estimator in ("ridge","huber"):
            delta=10 if event_name=="high_load" and estimator=="ridge" else -10
            event.append(dict(ba="SRP",target="peak",estimator=estimator,event=event_name,
                       pooled_persistent_days=str(n),episodes=str(episodes),
                       calendar_MAE_MW="100",observed_weather_MAE_MW=str(100+delta),
                       weather_minus_calendar_MAE_MW=str(delta),
                       exploratory_weekblock_2p5=str(delta-5),
                       exploratory_weekblock_97p5=str(delta+5)))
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
    def test_training_exclusion_sign_change_measured_not_inferred(self):
        a,b,c=fixtures()
        srp_original=next(x for x in b if x["ba"]=="SRP" and x["estimator"]=="ridge"
                          and x["training_variant"]=="original")
        srp_filtered=next(x for x in b if x["ba"]=="SRP" and x["estimator"]=="ridge"
                          and x["training_variant"]=="exclude_source_flagged_training_sensitivity")
        # Keep annual source identity for SRP original Ridge exactly at -10.
        srp_original["calendar_peak_MAE_MW"]="100"
        srp_original["weather_peak_MAE_MW"]="90"
        srp_original["weather_minus_calendar_MAE_MW"]="-10"
        srp_filtered["calendar_peak_MAE_MW"]="100"
        srp_filtered["weather_peak_MAE_MW"]="110"
        srp_filtered["weather_minus_calendar_MAE_MW"]="10"
        out=audit(a,b,c)
        row=next(x for x in out["source_flagged_training_sensitivity"]
                 if x["ba"]=="SRP" and x["estimator"]=="ridge")
        self.assertTrue(row["direction_reversal"])
        self.assertAlmostEqual(row["delta_change_mw"],20)
        self.assertTrue(row["training_only_sensitivity"])
        self.assertFalse(row["test_years_independently_blind"])
    def test_real_committed_srp_source_training_sign_reversal(self):
        # Genuine frozen aggregate CSVs; not an invented day-level dataset.
        root=Path(__file__).resolve().parents[1]
        r=audit(read(root/ANNUAL),read(root/PEAK),read(root/PERSIST))
        values={(v["ba"],v["estimator"]):v for v in r["source_flagged_training_sensitivity"]}
        self.assertEqual(len(values),8)
        ridge=values[("SRP","ridge")]
        huber=values[("SRP","huber")]
        self.assertAlmostEqual(ridge["original_training_delta_mae_mw"],15.178425,places=5)
        self.assertAlmostEqual(ridge["source_flagged_training_exclusion_delta_mae_mw"],-85.054114,places=5)
        self.assertTrue(ridge["direction_reversal"])
        self.assertAlmostEqual(ridge["calendar_mae_change_mw"],-462.320525,places=5)
        self.assertAlmostEqual(ridge["weather_mae_change_mw"],-562.553063,places=5)
        self.assertAlmostEqual(ridge["delta_change_mw"],
             ridge["weather_mae_change_mw"]-ridge["calendar_mae_change_mw"],places=4)
        self.assertFalse(huber["direction_reversal"])
        self.assertAlmostEqual(huber["delta_change_mw"],-1.419516,places=5)
        self.assertEqual(ridge["weather_winning_held_years_original"],1)
        self.assertEqual(ridge["weather_winning_held_years_training_sensitivity"],3)
        self.assertEqual(ridge["weather_winning_held_years_change"],2)
        self.assertEqual(huber["weather_winning_held_years_change"],0)
        self.assertFalse(ridge["individual_year_MAE_values_available_in_source"])
        self.assertFalse(r["outcome_underforecast_fraction_recomputed"])
    def test_original_srp_event_denominators_and_intervals(self):
        root=Path(__file__).resolve().parents[1]
        result=audit(read(root/ANNUAL),read(root/PEAK),read(root/PERSIST))
        groups={(x["event"],x["estimator"]):x for x in result["srp_persistent_event_contrasts"]}
        self.assertEqual(len(groups),6)
        expected={"cold":(95,31),"warm":(130,33),"high_load":(142,19)}
        for (event,estimator),row in groups.items():
            self.assertEqual((row["selected_event_days"],row["source_episodes"]),expected[event])
            self.assertLess(row["exploratory_weekblock_percentile_2p5"],
                            row["exploratory_weekblock_percentile_97p5"])
            self.assertFalse(row["is_valid_formal_confidence_interval"])
            self.assertTrue(row["conditional_on_retrospective_event_selection"])
        self.assertAlmostEqual(groups[("warm","ridge")]["weather_minus_calendar_mae_mw"],294.857414,places=5)
        self.assertAlmostEqual(groups[("warm","huber")]["weather_minus_calendar_mae_mw"],-266.567003,places=5)
    def test_reject_non_integer_three_year_win_count(self):
        a,b,c=fixtures()
        b[0]["weather_wins_of_3"]="2.5"
        with self.assertRaisesRegex(ValueError,"weather win count"):audit(a,b,c)
    def test_detects_event_denominator_mutation(self):
        a,b,c=fixtures()
        c[0]["pooled_persistent_days"]="94"
        c[1]["pooled_persistent_days"]="94"
        with self.assertRaisesRegex(ValueError,"denominator changed"):
            audit(a,b,c)
if __name__=="__main__":unittest.main()
