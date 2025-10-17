import unittest
import microbox_builder as mb


class TestModularArithmetic(unittest.TestCase):
    def test_modinv_small_primes(self):
        """Check that modinv returns correct inverses for small primes."""
        for p in (3, 5, 7, 11):
            for a in range(1, p):
                inv = mb.modinv(a, p)
                self.assertEqual((a * inv) % p, 1)

    def test_multiplicative_order_basic(self):
        """Test multiplicative orders for representative values."""
        # Orders in mod 7
        self.assertEqual(mb.multiplicative_order(3, 7), 6)  # 3 is a generator
        self.assertEqual(mb.multiplicative_order(2, 7), 3)  # 2^3 = 8 ≡ 1 mod 7
        self.assertEqual(mb.multiplicative_order(1, 7), 1)  # 1 has order 1
        # Orders in mod 5
        self.assertEqual(mb.multiplicative_order(2, 5), 4)
        self.assertEqual(mb.multiplicative_order(4, 5), 2)  # 4^2 = 16 ≡ 1 mod 5

    def test_enumerate_congruence_pairs_basic(self):
        """Verify that _enumerate_congruence_pairs returns expected solutions."""
        # In mod 5 with B=C=1 and even exponents there are four solutions
        sols = mb._enumerate_congruence_pairs(5, 1, 1, True, True)
        self.assertIsInstance(sols, list)
        # The solutions should include (0,0)
        self.assertIn((0, 0), sols)
        self.assertEqual(len(sols), 4)

    def test_discrete_log_generator_independence(self):
        """Rebuilding the discrete log table should not change solutions."""
        # Compute a set of solutions before rebuilding the log table
        p = 7
        sols_before = mb._enumerate_congruence_pairs(p, 3 % p, 5 % p, True, True)
        # Rebuild the discrete log data (may pick a different generator)
        mb._prepare_discrete_log_data()
        sols_after = mb._enumerate_congruence_pairs(p, 3 % p, 5 % p, True, True)
        self.assertEqual(sols_before, sols_after)

    def test_no_floats(self):
        """Ensure that microbox_builder does not use floating point constants."""
        import ast, inspect
        source = inspect.getsource(mb)
        tree = ast.parse(source)
        class FloatVisitor(ast.NodeVisitor):
            def __init__(self):
                self.floats = []
            def visit_Constant(self, node):
                if isinstance(node.value, float):
                    self.floats.append(node.value)
        visitor = FloatVisitor()
        visitor.visit(tree)
        self.assertFalse(visitor.floats, f"Found float constants: {visitor.floats}")


if __name__ == '__main__':
    unittest.main()