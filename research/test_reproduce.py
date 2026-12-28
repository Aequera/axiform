import unittest
from reproduce import first_difference


class ComparisonTests(unittest.TestCase):
    def test_same_nested_values_ignoring_dict_key_order(self):
        self.assertIsNone(first_difference({"a":[1,2],"b":False},{"b":False,"a":[1,2]}))

    def test_bool_is_not_integer(self):
        self.assertIn("type", first_difference({"x": True}, {"x": 1}))

    def test_nested_value_change(self):
        self.assertEqual(first_difference({"rows":[{"result":0}]},{"rows":[{"result":1}]}),
                         "$.rows[0].result: value differs")

    def test_missing_key(self):
        self.assertIn("missing", first_difference({"row": 0}, {}))

    def test_missing_row(self):
        self.assertIn("length", first_difference([1,2], [1]))


if __name__ == "__main__":
    unittest.main()
