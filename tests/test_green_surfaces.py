"""Green cards must remain legible in both resting and interaction states."""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def luminance(colour):
    rgb = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in rgb]
    return sum(v * weight for v, weight in zip(linear, (.2126, .7152, .0722)))


def contrast(a, b):
    low, high = sorted((luminance(a), luminance(b)))
    return (high + .05) / (low + .05)


class GreenSurfacesTest(unittest.TestCase):
    def test_dark_header_and_card_surfaces_are_visibly_distinct(self):
        tokens = (ROOT / 'source/css/00-foundation.css').read_text()
        dark = tokens.split('html[data-theme="dark"]{', 1)[1].split('}', 1)[0]
        card = re.search(r'--teal-soft:(#[0-9A-Fa-f]{6})', dark).group(1)
        header_a = re.search(r'--hdr-a:(#[0-9A-Fa-f]{6})', dark).group(1)
        header_b = re.search(r'--hdr-b:(#[0-9A-Fa-f]{6})', dark).group(1)
        self.assertGreaterEqual(contrast(card, header_a), 1.4)
        self.assertGreaterEqual(contrast(card, header_b), 1.4)

    def test_dark_card_text_contrast(self):
        tokens = (ROOT / 'source/css/00-foundation.css').read_text()
        dark = tokens.split('html[data-theme="dark"]{', 1)[1].split('}', 1)[0]
        css = (ROOT / 'source/css/55-green-surfaces.css').read_text()
        resting = re.search(r'--teal-soft:(#[0-9A-Fa-f]{6})', dark).group(1)
        dark_rules = css.split('/* Dark mode uses', 1)[1]
        # The hover green is --teal-hover now, not a hand-mixed literal, so the
        # rule must name the token and the token must clear the floor. Asserting
        # both is stronger than reading a literal out of the rule (2026-12-30).
        self.assertIn('background:var(--teal-hover)', dark_rules)
        self.assertNotRegex(dark_rules, r'background:#[0-9A-Fa-f]{6}',
                            'the hover green must be a token, not a hand-mixed literal')
        hover = re.search(r'--teal-hover:(#[0-9A-Fa-f]{6})', dark).group(1)
        for token in ('ink', 'ink-soft', 'saffron-text', 'teal'):
            text = re.search(r'--' + token + r':(#[0-9A-Fa-f]{6})', dark).group(1)
            for bg in (resting, hover):
                with self.subTest(token=token, background=bg):
                    self.assertGreaterEqual(contrast(text, bg), 4.5)

    def test_dark_hover_and_touch_keep_the_same_surfaces(self):
        css = (ROOT / 'source/css/55-green-surfaces.css').read_text().split('/* Dark mode uses', 1)[1]
        for selector in ('.welcome .w-day', '.grid.chapters > .card', '.stage-summary', '.res-card'):
            self.assertEqual(css.count(selector), 4, selector)
        self.assertIn('@media (hover:hover)', css)
        self.assertIn('@media (hover:none)', css)
        self.assertIn(':is(:active,.is-press)', css)


if __name__ == '__main__':
    unittest.main()
