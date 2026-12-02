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
