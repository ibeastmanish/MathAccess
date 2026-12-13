from unittest import TestCase
from math_access import MathNavigator, parse_math


class Boundaries(TestCase):
    def test_nested_fraction(self):
        n = MathNavigator(parse_math(r"\frac{x+1}{\sqrt{y^{2}+1}}"))
        self.assertFalse(n.up())
        self.assertTrue(n.down())
        self.assertFalse(n.left())
        self.assertTrue(n.right())
        self.assertFalse(n.right())
        self.assertEqual(n.current().kind, 'sqrt')
        self.assertTrue(n.up())
        self.assertEqual(n.current().kind, 'frac')

    def test_incomplete(self):
        for expression in ["", "x+", "x^", "x+(", "a=b=c", r"\frac{1}", "x)", "1+{}", r"\unknown{a}"]:
            with self.subTest(expression=expression), self.assertRaises(ValueError):
                parse_math(expression)

    def test_group_and_product(self):
        self.assertEqual(parse_math("2(x+3)").to_speech(),
                         "2 times open parenthesis x plus 3 close parenthesis")
        self.assertEqual(parse_math(r"x\pm 2\times y").to_speech(), "x plus or minus 2 times y")

    def test_negation_outside_power(self):
        self.assertEqual(parse_math("-a^{2}").label, "negative")
        self.assertEqual(parse_math("(-a)^{2}").kind, "sup")
