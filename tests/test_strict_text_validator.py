"""Regression tests for the lossless Sanskrit spelling checks."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "source"))
import check_padas as validator  # noqa: E402


class StrictTextValidatorTests(unittest.TestCase):
    def test_devanagari_preserves_phonemic_diacritics(self):
        self.assertEqual(validator.deva_to_iast("अविनश्यन्तम्"), "avinaśyantam")
        self.assertNotEqual(
            validator.strict_key(validator.deva_to_iast("अविनश्यन्तम्")),
            validator.strict_key("avināśyantam"),
        )

    def test_explicit_anusvara_conventions_only(self):
        self.assertEqual(validator.strict_key("saṃgha"), validator.strict_key("saṅgha"))
        self.assertEqual(validator.strict_key("saṁnyāsī"), validator.strict_key("sannyāsī"))
        self.assertEqual(validator.deva_to_iast("श्रद्धावाँल्लभते"), "śraddhāvām̐llabhate")
        self.assertEqual(validator.strict_key("śraddhāvām̐llabhate"),
                         validator.strict_key("śraddhāvāṃllabhate"))
        self.assertNotEqual(validator.strict_key("tāmasa"), validator.strict_key("tamasa"))
        self.assertNotEqual(validator.strict_key("karśayantaḥ"), validator.strict_key("karṣayantaḥ"))

    def test_e_before_u_allows_y_lopa_without_changing_vowels(self):
        forms = validator.ext_sandhi("rathopasthe", "upāviśat")
        self.assertIn("rathopasthayupāviśat", forms)
        self.assertIn("rathopasthaupāviśat", forms)
        self.assertNotIn("rathopasthopāviśat", forms)

    def test_no_word_spelling_exceptions_after_kratu_normalization(self):
        self.assertEqual(validator.WORD_SPELLING_CONVENTIONS, set())
        self.assertNotEqual(validator.strict_key(validator.deva_to_iast("क्रतुः")),
                            validator.strict_key("kratur"))
        self.assertEqual(validator.strict_key(validator.deva_to_iast("क्रतुः")),
                         validator.strict_key("kratuḥ"))



if __name__ == "__main__":
    unittest.main()
