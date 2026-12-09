import unittest
from datetime import date
from fristen_de import (
    berechne_kuendigungsstichtag,
    berechne_mieter_kuendigung,
    berechne_pflegeleistung,
    berechne_widerspruchsfrist,
)


class TestFristen(unittest.TestCase):
    def test_widerspruch_with_4day_postal_fiction(self):
        # 2026-05-04 (Mon) + 4 days = 2026-05-08 (Fri) -> +1 month = 2026-06-08 (Mon)
        res = berechne_widerspruchsfrist(bescheid_datum=date(2026, 5, 4), per_post_inland=True)
        self.assertEqual(res["bekanntgabe"], "2026-05-08")
        self.assertEqual(res["fristende"], "2026-06-08")

    def test_mieter_kuendigung_3rd_workday(self):
        on_time = berechne_mieter_kuendigung(zugang=date(2026, 3, 3))
        late = berechne_mieter_kuendigung(zugang=date(2026, 3, 5))
        self.assertTrue(on_time["monat_zaehlt_mit"])
        self.assertEqual(on_time["vertragsende"], "2026-05-31")
        self.assertFalse(late["monat_zaehlt_mit"])
        self.assertEqual(late["vertragsende"], "2026-06-30")

    def test_kuendigungsstichtag(self):
        self.assertEqual(berechne_kuendigungsstichtag(vertragsende=date(2026, 12, 31), frist_monate=1), "2026-11-30")

    def test_kombinationsleistung_pg3(self):
        res = berechne_pflegeleistung(pflegegrad=3, sachleistung_prozent=40)
        self.assertEqual(res["pflegegeld_eur"], 359.40)
        self.assertEqual(res["sachleistung_eur"], 598.80)
        self.assertEqual(res["entlastungsbetrag_eur"], 131)
        self.assertEqual(res["gemeinsamer_jahresbetrag_eur"], 3539)


if __name__ == "__main__":
    unittest.main()
