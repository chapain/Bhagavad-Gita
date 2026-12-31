"""Reviewed reference-conflict regressions, not an automated semantic oracle.

The offline snapshot preserves editorial decisions made against pinned online
sources. It is test-only context, never an alternative runtime content store.
See docs/padachheda-conflict-resolution.md for sources, variants and limits.

Amended 2026-11-04 by the semantic audit (docs/semantic-audit.md): the 1.13
instrument rows are aligned to the verse's own literal — bherī "drums",
paṇava "kettledrums", ānaka "tabors" in English, and the Hindi horn row to
"तुरहियाँ" as its literal reads. The earlier batch had already put the Nepali
rows right and had marked this verse "not fully verified"; the English half
was left behind. Nothing else in the snapshot moved.

Amended 2026-11-12 by the all-700 renderings pass: the 2.09 Hindi literal now
addresses Arjuna as परंतप, the form the Hindi column uses in 4.02, 4.05 and
4.33. The pinned snapshot had शत्रुतापन, which was then the Nepali form (2.03,
4.05, 4.33, 7.27, 9.03, 10.40, 18.41 all read शत्रुतापन in Nepali). PR #98
(2026-11-23) corrected that spelling to शत्रुतापक in the Nepali literals, so
the Nepali column now reads शत्रुतापक where this note originally recorded
शत्रुतापन. The IAST gloss
row for परन्तप already reads "Parantapa", so only the Hindi rendering moved.

Amended 2026-11-21 by PR #89 (Arjuna addresses Kṛṣṇa with honorific तपाईं,
not तिमी): the 11.44 त्वाम् Nepali gloss in the snapshot now reads तपाईंलाई
to match source/ch11.json. The 11.47 entry is Kṛṣṇa speaking to Arjuna and
deliberately keeps तिमीलाई — the honorific pass does not run in that direction.

Amended 2026-11-22 by the word-row/literal follow-up: at 6.09 द्वेष्य is
one who is hated, not one who hates. The English gloss and three literals
are clarified; सुहृत् also gets हितैषी to distinguish the neighbouring मित्र.
The prior restoration of sinners and all other rows remain.
The 11.44 त्वाम् Hindi row now also uses the respectful आपको.
In 18.53 ब्रह्मभूयाय and the three literals now retain becoming Brahman;
the settled nirmamaḥ / परिग्रह wording remains untouched.
The later 2.71 translation review renders nirahaṅkāra as freedom from ego
while retaining nirmama as freedom from possessiveness in all paraphrases.

The later paraphrase review clarifies 3.30 ne non-possessiveness, preserves
4.28 yoga alongside study and knowledge, and distinguishes the relationships
in all 6.09 paraphrases; their word rows and literals are unchanged.

Amended 2026-11-23 by the honorific-agreement pass: the 2.09 बभूव Nepali
gloss now reads भए, matching the literal's मौन भए (was भयो). The Hindi row
(हुआ) and the literal already agreed, so only the Nepali column moved.

Amended 2026-11-27 by the whole-book word-gloss case-marker pass: stripped
redundant modifier/appositive case postpositions in 6.19 (यतचित्तस्य), 11.12
(तस्य), and 11.44 (ईशम्) so only the head noun/pronoun carries the postposition.

Amended 2026-12-30 by the case-marker pass (owner rule: a gloss must read
natural in its own language, so the bracket follows the literal). 2.09 now
carries हृषीकेश (से) / गोविन्द (से): the Hindi literal says "हृषीकेश से ऐसा
कहकर ... गोविन्द से कहा", where से marks the addressee of कहना — the older
(को) mirrored the Sanskrit accusative हृषीकेशम् instead.

Amended 2026-12-09 by the full-book Nepali alignment sweep: fixed 1sg nasal
छैनँ in 2.09 literal, ergative -ले in 2.71 literal, and opening/closing
quotation marks in 18.53 paraphrase.

Amended 2026-12-12 by anvaya-order phrase review: in 2.06, changed the
contextually locative “stand before us” gloss from स्थित to उभिएका / खड़े,
matching the complete Nepali/Hindi literals.

Amended 2026-12-29 by the joined-gloss validity audit of chapters 1, 2 and 4:
at 1.09 the Hindi row for मत् now reads मेरे, agreeing with the possessed
plural noun it governs (बल/सैन्यम्) — the masc.sg. मेरा was ungrammatical.
"""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = json.loads((ROOT / 'tests/fixtures/reference_conflicts.json').read_text())


def edition():
    return {v['n']: v for c in range(1, 19)
            for t in json.loads((ROOT / f'source/ch{c}.json').read_text())['themes']
            for p in t['parts'] for v in p['sutras']}


class ReferenceConflictTests(unittest.TestCase):
    def test_eighteen_reviewed_verses_match_sourced_decisions(self):
        self.assertEqual(set(EXPECTED), {
            '1.08', '1.09', '1.13', '2.06', '2.09', '2.71', '3.30', '4.28',
            '6.09', '6.19', '6.29', '9.16', '9.34', '11.12', '11.44',
            '11.47', '12.13', '18.53'})
        current = edition()
        for number, expected in EXPECTED.items():
            with self.subTest(verse=number):
                v = current[number]
                actual = {'printed': [v['d'], v['t']],
                          'flow_text': [[f['d'], f['t']] for f in v['flow']],
                          'words': [f['words'] for f in v['flow']],
                          'lits': v['lits'], 'paras': v['paras']}
                self.assertEqual(actual, expected)

    def test_all_nirmama_occurrences_explain_non_possessiveness(self):
        found = []
        for number, v in edition().items():
            for f in v['flow']:
                for w in f['words']:
                    if w[1] == 'nirmamaḥ':
                        found.append(number)
                        self.assertEqual(w[3:], ['मेरोपनरहित', '‘मेरा’ भाव से रहित'])
        self.assertEqual(found, ['2.71', '3.30', '12.13', '18.53'])

    def test_retained_relative_indefinite_and_independent_evams(self):
        current = edition()
        self.assertEqual([w[1] for f in current['9.34']['flow'] for w in f['words']],
                         ['manmanāḥ', 'bhava', 'madbhaktaḥ', 'madyājī', 'mām',
                          'namaskuru', 'mām', 'eva', 'eṣyasi', 'yuktvā', 'evam',
                          'ātmānam', 'matparāyaṇaḥ'])
        rows = [w for f in current['12.19']['flow'] for w in f['words']]
        i = next(i for i, w in enumerate(rows) if w[1] == 'yena')
        self.assertEqual([w[1] for w in rows[i:i + 2]], ['yena', 'kenacit'])
        self.assertIn('content with anything', current['12.19']['lits']['en'])
        self.assertIn('जे पनि पाए', current['12.19']['lits']['ne'])
        self.assertIn('जो कुछ मिले', current['12.19']['lits']['hi'])


if __name__ == '__main__':
    unittest.main()
