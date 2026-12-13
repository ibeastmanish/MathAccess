import unittest
from math_access import MathNavigator, parse_math


class MathAccessTests(unittest.TestCase):
    def test_quadratic_formula_speech_and_navigation(self) -> None:
        ast = parse_math(r"\frac{-b + \sqrt{b^{2} - 4ac}}{2a}")
        self.assertIn("fraction with numerator", ast.to_speech())
        self.assertIn("b squared minus", ast.to_speech())

        nav = MathNavigator(ast)
        self.assertEqual(nav.current().kind, "frac")
        self.assertTrue(nav.down())
        self.assertIn("plus", nav.current().to_speech())
        self.assertTrue(nav.right())
        self.assertIn("2", nav.current().to_speech())
        self.assertTrue(nav.up())
        self.assertEqual(nav.current().kind, "frac")


if __name__ == "__main__":
    unittest.main()
