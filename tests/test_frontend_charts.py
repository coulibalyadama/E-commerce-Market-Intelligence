import unittest

from frontend.charting import build_bar_chart


class ChartRenderingTests(unittest.TestCase):

    def test_bar_chart_uses_zero_based_scale_and_descending_values(self):
        chart = build_bar_chart(
            {
                "label": ["Lower", "Higher"],
                "average_price": [25.0, 100.0]
            },
            "label",
            "average_price",
            "Average price"
        ).to_dict()

        self.assertEqual(
            chart["encoding"]["x"]["scale"]["domainMin"],
            0
        )
        self.assertEqual(
            chart["encoding"]["y"]["sort"],
            {"field": "average_price", "order": "descending"}
        )

    def test_bar_chart_rejects_mismatched_label_and_value_counts(self):
        with self.assertRaises(ValueError):
            build_bar_chart(
                {"label": ["Only label"], "price": [10.0, 20.0]},
                "label",
                "price",
                "Prices"
            )


if __name__ == "__main__":
    unittest.main()
