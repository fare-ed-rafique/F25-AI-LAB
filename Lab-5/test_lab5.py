"""Tests for Lab 5 Minimax and alpha-beta implementations."""

import unittest

from lab5_minimax import alpha_beta, minimax, prepare_tree, tree_levels


class MinimaxTests(unittest.TestCase):
    def test_manual_tree_minimax_value_and_padding(self):
        leaves, depth = prepare_tree([3, 5, 2, 9, 0, 7])
        self.assertEqual(leaves, [3, 5, 2, 9, 0, 7, 0, 0])
        self.assertEqual(depth, 3)
        result = minimax(leaves, depth)
        self.assertEqual(result.value, 5)
        self.assertEqual(result.evaluated_leaves, 8)
        self.assertEqual(tree_levels(leaves, depth), [[5], [5, 0], [5, 9, 7, 0], leaves])

    def test_alpha_beta_preserves_value_and_counts_original_order(self):
        leaves, depth = prepare_tree([3, 5, 2, 9, 0, 7])
        plain = minimax(leaves, depth)
        pruned = alpha_beta(leaves, depth)
        self.assertEqual(pruned.value, plain.value)
        self.assertEqual(pruned.evaluated_leaves, 8)
        self.assertEqual(pruned.pruned_leaves, 0)

    def test_reordering_can_prune_without_changing_minimax_value(self):
        leaves, depth = prepare_tree([3, 5, 2, 9, 0, 7])
        leaves[2], leaves[3] = leaves[3], leaves[2]
        plain = minimax(leaves, depth)
        pruned = alpha_beta(leaves, depth)
        self.assertEqual(plain.value, 5)
        self.assertEqual(pruned.value, 5)
        self.assertEqual(plain.evaluated_leaves, 8)
        self.assertEqual(pruned.evaluated_leaves, 7)
        self.assertEqual(pruned.pruned_leaves, 1)

    def test_single_leaf_and_invalid_inputs(self):
        self.assertEqual(minimax([42], 0).value, 42)
        self.assertEqual(alpha_beta([42], 0).evaluated_leaves, 1)
        with self.assertRaises(ValueError):
            prepare_tree([])
        with self.assertRaises(ValueError):
            minimax([1, 2, 3], 1)


if __name__ == "__main__":
    unittest.main()
