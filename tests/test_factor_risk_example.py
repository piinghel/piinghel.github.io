import unittest
from fractions import Fraction
from pathlib import Path

import yaml


def multiply(left, right):
    columns = tuple(zip(*right, strict=True))
    return tuple(
        tuple(sum(x * y for x, y in zip(row, column, strict=True)) for column in columns)
        for row in left
    )


class FactorRiskExampleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "_data/factor_risk_example.yml"
        tables = yaml.safe_load(path.read_text())
        cls.matrices = {
            name: tuple(
                tuple(Fraction(str(value)) for value in row) for row in table["values"]
            )
            for name, table in tables.items()
        }

    def test_factor_risk_and_spread(self):
        matrices = self.matrices
        exposures = matrices["exposures"]
        self.assertEqual(tuple(row[0] for row in exposures), (1, 1, 1))
        transposed = tuple(zip(*exposures, strict=True))
        # Market variance 4, momentum variance 1, no covariance, as in the text.
        factor_risk = multiply(multiply(exposures, ((4, 0), (0, 1))), transposed)
        self.assertEqual(factor_risk, matrices["factor_stock_covariance"])
        variance = (4, 4, 1)
        total = tuple(
            tuple(value + variance[i] if i == j else value for j, value in enumerate(row))
            for i, row in enumerate(factor_risk)
        )
        self.assertEqual(total, matrices["total_stock_covariance"])
        spread = ((Fraction(1, 2),), (Fraction(-1, 2),), (0,))
        self.assertEqual(multiply(transposed, spread), ((0,), (1,)))
        self.assertEqual(
            multiply(tuple(zip(*spread, strict=True)), multiply(total, spread)),
            ((3,),),
        )

    def test_residual_correlation_numbers_in_part_two(self):
        factor = self.matrices["factor_stock_covariance"]
        volatility = (2, 2, 1)

        def spread_variance(correlation, weights):
            total = tuple(
                tuple(
                    factor[i][j]
                    + (
                        volatility[i] ** 2
                        if i == j
                        else (correlation * 4 if {i, j} == {0, 1} else 0)
                    )
                    for j in range(3)
                )
                for i in range(3)
            )
            column = tuple((w,) for w in weights)
            return multiply(tuple(zip(*column)), multiply(total, column))[0][0]

        spread = (Fraction(1, 2), Fraction(-1, 2), 0)
        self.assertEqual(spread_variance(0, spread), 3)
        self.assertEqual(spread_variance(Fraction(3, 5), spread), Fraction(9, 5))
        self.assertEqual(spread_variance(Fraction(3, 10), spread), Fraction(12, 5))
        self.assertEqual(spread_variance(Fraction(4, 5), spread), Fraction(7, 5))
        both = (Fraction(1, 2), Fraction(1, 2), 0)
        self.assertEqual(
            spread_variance(Fraction(3, 5), both) - spread_variance(0, both),
            Fraction(6, 5),
        )
        # Principal components of the A-B correlation block: 1 +/- 0.6.
        common, opposed = 1 + Fraction(3, 5), 1 - Fraction(3, 5)
        self.assertEqual((common, opposed), (Fraction(8, 5), Fraction(2, 5)))
        # Keeping the common component leaves 0.2 per stock on the diagonal of U;
        # half shrinkage adds 0.5 * 0.2 along the unit common direction.
        leftover = 1 - common / 2
        self.assertEqual(common + Fraction(1, 2) * leftover, Fraction(17, 10))
