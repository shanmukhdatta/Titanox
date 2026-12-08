import unittest
from titanox.logic import Syntax, parse_statement, parse_literal, evaluate, field_set, compare


class LogicTest(unittest.TestCase):
    def test_types_and_exact_units(self):
        self.assertEqual(parse_literal("93.000 HRS"),{"type":"number","value":"93","unit":"h"})
        self.assertEqual(parse_literal("16 °C")["unit"],"°c")
        self.assertEqual(parse_literal('"16 °C"')["value"],"16 °C")
        self.assertEqual(parse_literal("2027-01-04")["type"],"date")
        self.assertTrue(compare(parse_literal("2027-01-04"),parse_literal("2027-02-01"),"<"))
        self.assertIsNone(compare(parse_literal("2 kg"),parse_literal("2000 g"),"=="))
        self.assertTrue(compare(parse_literal("true"),parse_literal("false"),"!="))
        self.assertTrue(compare(parse_literal('"A"'),parse_literal('"A"'),"=="))

    def test_policy_structure(self):
        p=parse_statement("RULE demo: case.hours >= 80 hours AND (case.level <= 3 OR NOT case.confirmed = false) UNLESS case.exempt = true")
        self.assertEqual(field_set(p["condition"]),{"case.hours","case.level","case.confirmed"})
        self.assertEqual(field_set(p["exception"]),{"case.exempt"})

    def test_fail_closed_invalid(self):
        for s in ["FACT a = NaN", "FACT c = 2025-02-29", "RULE x: a >= 1 kg because 2 kg",
                  "RULE x: a == true();", "RULE x: a >= 0 foo", "RULE x: a >= 16 mA UNLESS",
                  "RULE x: a < true", "FACT a = 1234567890123456789012345678901", "FACT a = 1 and 2"]:
            with self.subTest(s=s),self.assertRaises(Syntax):
                parse_statement(s)

    def test_missing_stays_unknown_and_conflict_is_visible(self):
        p=parse_statement("RULE x: NOT case.unsafe = true")
        unknown=lambda field:{"status":"unknown","refs":[],"reason":"missing"}
        self.assertEqual(evaluate(p["condition"],unknown)["status"],"unknown")
        conflict=lambda field:{"status":"conflict","refs":["source"],"reason":"opposition"}
        self.assertEqual(evaluate(p["condition"],conflict)["status"],"conflict")


if __name__=="__main__":
    unittest.main()
