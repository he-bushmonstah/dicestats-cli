import io
import json
import random
import unittest
from contextlib import redirect_stdout

from dicestats.cli import main
from dicestats.dice import DiceError, parse_spec, roll_many, roll_once
from dicestats.histogram import render, summary


class ParseSpecTest(unittest.TestCase):
    def test_plain_expression(self):
        spec = parse_spec("3d6")
        self.assertEqual((spec.count, spec.sides, spec.modifier), (3, 6, 0))
        self.assertEqual(spec.minimum, 3)
        self.assertEqual(spec.maximum, 18)
        self.assertEqual(spec.label(), "3d6")

    def test_modifier_round_trip(self):
        spec = parse_spec("2d8+1")
        self.assertEqual(spec.label(), "2d8+1")
        self.assertEqual(spec.minimum, 3)
        self.assertEqual(spec.maximum, 17)

    def test_negative_modifier(self):
        spec = parse_spec("1d20-2")
        self.assertEqual(spec.modifier, -2)
        self.assertEqual(spec.minimum, -1)

    def test_rejects_garbage(self):
        for bad in ["d6", "3x6", "0d6", "3d1", "", "3d6+"]:
            with self.assertRaises(DiceError):
                parse_spec(bad)


class RollTest(unittest.TestCase):
    def test_single_roll_stays_in_range(self):
        spec = parse_spec("3d6")
        rng = random.Random(1)
        for _ in range(50):
            total = roll_once(spec, rng)
            self.assertGreaterEqual(total, 3)
            self.assertLessEqual(total, 18)

    def test_seed_is_repeatable(self):
        spec = parse_spec("2d10")
        first = roll_many(spec, 25, seed=7)
        second = roll_many(spec, 25, seed=7)
        self.assertEqual(first, second)
        self.assertEqual(len(first), 25)

    def test_different_seeds_differ(self):
        spec = parse_spec("2d10")
        self.assertNotEqual(roll_many(spec, 25, seed=1), roll_many(spec, 25, seed=2))

    def test_zero_rolls_rejected(self):
        with self.assertRaises(DiceError):
            roll_many(parse_spec("1d6"), 0)


class HistogramTest(unittest.TestCase):
    def test_every_face_listed(self):
        text = render(parse_spec("1d4"), [1, 2, 2, 4])
        self.assertIn("1d4", text)
        for face in range(1, 5):
            self.assertIn(f"{face:>4}", text)

    def test_summary_counts(self):
        data = summary(parse_spec("1d4"), [1, 2, 2, 4])
        self.assertEqual(data["rolls"], 4)
        self.assertEqual(data["counts"], {1: 1, 2: 2, 4: 1})
        self.assertEqual(data["min"], 1)
        self.assertEqual(data["max"], 4)

    def test_empty_rolls_rejected(self):
        with self.assertRaises(ValueError):
            render(parse_spec("1d6"), [])


class CliTest(unittest.TestCase):
    def run_cli(self, argv):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = main(argv)
        return code, buffer.getvalue()

    def test_default_histogram(self):
        code, out = self.run_cli(["3d6", "--rolls", "200", "--seed", "7"])
        self.assertEqual(code, 0)
        self.assertIn("3d6", out)
        self.assertIn("rolls=200", out)

    def test_json_output(self):
        code, out = self.run_cli(["2d6", "--rolls", "50", "--seed", "1", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["spec"], "2d6")
        self.assertEqual(payload["rolls"], 50)

    def test_width_is_clamped(self):
        code, out = self.run_cli(["1d2", "--rolls", "10", "--seed", "2", "--width", "1"])
        self.assertEqual(code, 0)
        self.assertIn("1d2", out)

    def test_bad_expression_exits_two(self):
        with self.assertRaises(SystemExit) as caught:
            main(["3x6", "--rolls", "5"])
        self.assertEqual(caught.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
