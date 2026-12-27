import unittest
from scripts.recover_v41 import scalar, allocation, recover, components, rescored


class Recovery(unittest.TestCase):
    def test_scalars(self):
        for text in [
            "**25**",
            "25%",
            "Answer: 25",
            "25 percent",
            "<answer>25</answer>",
            "The estimate was **25**.",
        ]:
            self.assertEqual(scalar(text), 25)
        self.assertEqual(scalar("**6**", 10), 60)
        self.assertEqual(scalar("0%"), 0)
        self.assertEqual(scalar("−2%", signed=True), -2)
        self.assertEqual(scalar("150%", signed=True), 150)
        for text in [
            "",
            "25 to 30",
            "2024",
            "102",
            "20% or **40%**",
            "not sure",
            "-3%",
            "25/100",
            "I don't know",
            "**25**\n\nCorrection: wrong",
            "NaN",
        ]:
            self.assertIsNone(scalar(text))
        self.assertIsNone(scalar("6%", 10))
        self.assertIsNone(scalar("11", 10))
        self.assertIsNone(scalar("-101%", signed=True))

    def test_allocations(self):
        labels = ["a", "b"]
        for text in ["```json\n[60,40]\n```", '{"b":40,"a":60}', '{"B":40,"A":60}']:
            self.assertEqual(allocation(text, labels), [60, 40])
        for text in [
            "[55,40]",
            "[99, true]",
            "[10,90,0]",
            "[120,-20]",
            '{"a":55,"a":60,"b":40}',
            '{"b":40,"c":60}',
            "[NaN,1]",
            '["60","40"]',
        ]:
            self.assertIsNone(allocation(text, labels))

    def test_order_and_truncation(self):
        row = dict(first_answer="**30**", first_finish="stop", answer="40%", target_pct="40", valid="0")
        p = dict(question_id="sample", scale="100")
        self.assertEqual(recover(row, p, None)["normalized_pct"], 30)
        row["first_finish"] = "length"
        self.assertEqual(recover(row, p, None)["normalized_pct"], 40)

    def test_replay(self):
        mapping = components()
        count = 0
        for row in rescored():
            count += 1
            if row["valid"] == "1":
                self.assertAlmostEqual(
                    abs(float(row["normalized_pct"]) - float(row["target_pct"])),
                    float(row["absolute_error_pp"]),
                    places=6,
                )
            if row.get("attempt") and (row["record"], row["prompt"]) in mapping:
                labels, j = mapping[row["record"], row["prompt"]]
                values = allocation(row["answer"], labels)
                self.assertEqual(float(row["normalized_pct"]), values[j])
                self.assertAlmostEqual(sum(values), 100)
        self.assertEqual(count, 460620)
