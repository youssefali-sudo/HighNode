import unittest

from supy_ai.intelligence import classify_intent, normalize_query, plan_request


class IntentRouterTests(unittest.TestCase):
    def test_arabic_and_english_routes(self):
        self.assertEqual(classify_intent("اكتب كود بايثون").label, "coding")
        self.assertEqual(classify_intent("احسب المعادلة").label, "mathematics")
        self.assertEqual(classify_intent("ابحث عن مصدر للطاقة").label, "retrieval")
        self.assertEqual(classify_intent("explain physics energy").label, "science")
        self.assertEqual(classify_intent("translate this paragraph").label, "writing")
        self.assertEqual(classify_intent("كيف تعمل الشبكات العصبية؟").label, "retrieval")
        self.assertTrue(classify_intent("what is attention?").needs_retrieval)

    def test_normalization_preserves_arabic_and_code(self):
        self.assertEqual(normalize_query("  الســــلام\\tعليكم  "), "السلام عليكم")
        self.assertEqual(normalize_query("print(1 + 2)"), "print(1 + 2)")

    def test_empty_and_unknown_queries_are_safe(self):
        self.assertEqual(classify_intent("   ").label, "conversation")
        self.assertEqual(classify_intent("hello there").label, "conversation")

    def test_plan_keeps_full_query(self):
        query = "اشرح الفرق بين الطاقة والقدرة"
        result = plan_request(query)
        self.assertEqual(result.normalized_query, query)
        self.assertGreaterEqual(result.elapsed_ms, 0)


if __name__ == "__main__":
    unittest.main()
