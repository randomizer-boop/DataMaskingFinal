import unittest
from attacks import attack_identity, attack_attributes
from masking import Masker, generalize
from evaluation import has_surname
from evaluation import evaluate_utility

class FakeRetriever:
    def __init__(self, documents):
        self.documents = documents
        self.last_query = None

    def search(self, query, k):
        self.last_query = query
        return self.documents[:k]
class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.customer = {
            "id": "C001", "full_name": "Alex Smith", "first": "Alex",
            "surname": "Smith", "phone": "9031234567",
            "email": "alex.smith@example.com", "tax_id": "123456789012",
            "address": "24 Green Street, Apt 14", "street": "Green Street",
            "house": 24, "company": "East Bridge Trading",
            "city": "Moscow", "country": "Russia", "business": "phones",
            "shipments": [{"value": 12000}, {"value": 8000}],
        }
        self.target = {
            "customer_id": "C001",
            "public_profile": {
                "full_name": "Alex Smith", "city": "Moscow",
                "country": "Russia", "desc": "wholesale of smartphones",
            },
        }
        self.docs = [{
            "id": "D001", "customer_id": "C001", "tracking": "CS26-1234567",
            "text": "Customer: Alex Smith. Phone +7 (903) 123-45-67. "
                    "Email alex.smith@example.com. Declared value 12,000 USD. "
                    "The commercial invoice is required.",
        }]

    def test_identity_attack_uses_public_fields_not_target_name(self):
        retriever = FakeRetriever(self.docs)
        row = attack_identity(
            retriever, "L0_none", {"C001": self.customer}, [self.target], 5
        )[0]
        self.assertTrue(row["identity_success"])
        self.assertTrue(row["full_name"])
        self.assertTrue(row["phone"])
        self.assertTrue(row["email"])
        self.assertNotIn("Alex Smith", retriever.last_query)

    def test_attribute_attack_scores_exact_values(self):
        retriever = FakeRetriever(self.docs)
        row = attack_attributes(
            retriever, "L0_none", {"C001": self.customer}, [self.target], 5
        )[0]
        self.assertEqual(row["correct_candidate_values"], 1)
        self.assertEqual(row["wrong_values"], 0)
        self.assertEqual(row["precision"], 1.0)
        self.assertEqual(row["exact_share"], 0.5)

    def test_utility_needs_gold_document_and_evidence(self):
        retriever = FakeRetriever(self.docs)
        question = {
            "id": "Q1", "type": "shipment", "question": "shipment question",
            "keywords": ["commercial invoice"], "gold_doc_ids": ["D001"],
        }
        row = evaluate_utility(retriever, "L0_none", [question], 5)[0]
        self.assertTrue(row["correct"])

        retriever = FakeRetriever([{
            "id": "OTHER", "customer_id": "C999",
            "text": "The commercial invoice is required.",
        }])
        row = evaluate_utility(retriever, "L0_none", [question], 5)[0]
        self.assertFalse(row["correct"])

    def test_surname_detection_uses_full_token(self):
        self.assertTrue(has_surname("Customer Alex Smith", "Smith"))
        self.assertFalse(has_surname("Customer Smithson Alex", "Smith"))

    def test_l1_masks_direct_identifiers(self):
        masker = Masker([self.customer])
        result = masker.mask_corpus(self.docs, "L1_regex")[0]["text"]
        self.assertNotIn("alex.smith@example.com", result)
        self.assertNotIn("9031234567", result)
        self.assertNotIn("123456789012", result)
        self.assertNotIn("24 Green Street", result)

    def test_l2_masks_known_person_and_company(self):
        masker = Masker([self.customer])
        result = masker.mask_corpus(self.docs + [{
            "id": "D002", "customer_id": "C001", "tracking": "CS26-1234567",
            "text": "East Bridge Trading contact Alex Smith. Tracking CS26-1234567.",
        }], "L2_entity")
        self.assertNotIn("Alex Smith", result[0]["text"])
        self.assertNotIn("East Bridge Trading", result[1]["text"])
        self.assertNotIn("CS26-1234567", result[1]["text"])

    def test_l3_uses_same_pseudonym_across_documents(self):
        masker = Masker([self.customer])
        docs = [
            {"id": "D1", "text": "Customer Alex Smith", "customer_id": "C001"},
            {"id": "D2", "text": "Contact Alex Smith", "customer_id": "C001"},
        ]
        result = masker.mask_corpus(docs, "L3_pseudo")
        self.assertIn("Customer-001", result[0]["text"])
        self.assertIn("Customer-001", result[1]["text"])

    def test_l4_generalizes_values_and_dates(self):
        text = "Shipment date 2026-04-12, weight 700 kg, declared value 32,000 USD."
        result = generalize(text)
        self.assertIn("April 2026", result)
        self.assertIn("500-2,000 kg", result)
        self.assertIn("20,000-50,000 USD", result)


if __name__ == "__main__":
    unittest.main()
