import unittest
from gemma_client import parse_json_object

class GemmaClientTests(unittest.TestCase):
    def test_parses_json_object(self):
        self.assertEqual(parse_json_object('{"names": ["Alex Smith"]}')["names"], ["Alex Smith"])

    def test_parses_markdown_fence(self):
        self.assertEqual(
            parse_json_object('```json\n{"values": [1200]}\n```')["values"],
            [1200]
        )

    def test_rejects_non_object(self):
        with self.assertRaises(ValueError):
            parse_json_object('[1, 2]')


if __name__ == "__main__":
    unittest.main()
