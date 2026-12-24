"""Minimax and alpha-beta pruning with leaf counters and trace output."""

import math
from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class Result:
    value: int
    evaluated_leaves: int
    pruned_leaves: int
    trace: List[str]


def prepare_tree(scores: List[int], padding_value: int = 0) -> Tuple[List[int], int]:
    if not scores:
        raise ValueError("the game tree must contain at least one terminal utility")
    depth = math.ceil(math.log2(len(scores))) if len(scores) > 1 else 0
    padded = list(scores)
    padded.extend([padding_value] * ((2 ** depth) - len(padded)))
    return padded, depth


def minimax(scores: List[int], target_depth: int) -> Result:
    if len(scores) != 2 ** target_depth:
        raise ValueError("scores must contain exactly 2**target_depth leaves")
    count = 0
    trace = []

    def visit(depth: int, index: int, max_turn: bool) -> int:
        nonlocal count
        if depth == target_depth:
            count += 1
            trace.append("evaluate leaf {} = {}".format(index, scores[index]))
            return scores[index]

        left = visit(depth + 1, index * 2, not max_turn)
        right = visit(depth + 1, index * 2 + 1, not max_turn)
        value = max(left, right) if max_turn else min(left, right)
        trace.append(
            "{} node {}: {}({}, {}) = {}".format(
                "MAX" if max_turn else "MIN",
                index,
                "max" if max_turn else "min",
                left,
                right,
                value,
            )
        )
        return value

    value = visit(0, 0, True)
    return Result(value, count, 0, trace)


def alpha_beta(scores: List[int], target_depth: int) -> Result:
    if len(scores) != 2 ** target_depth:
        raise ValueError("scores must contain exactly 2**target_depth leaves")
    count = 0
    pruned = 0
    trace = []

    def visit(
        depth: int, index: int, max_turn: bool, alpha: float, beta: float
    ) -> int:
        nonlocal count, pruned
        if depth == target_depth:
            count += 1
            trace.append(
                "evaluate leaf {} = {} (alpha={}, beta={})".format(
                    index, scores[index], alpha, beta
                )
            )
            return scores[index]

        if max_turn:
            value = float("-inf")
            for child in range(2):
                value = max(
                    value,
                    visit(depth + 1, index * 2 + child, False, alpha, beta),
                )
                alpha = max(alpha, value)
                if alpha >= beta:
                    skipped = (2 ** (target_depth - depth - 1)) * (1 - child)
                    pruned += skipped
                    if skipped:
                        trace.append(
                            "PRUNE remaining child of MAX node {}: {} leaf/leaves "
                            "(alpha={} >= beta={})".format(index, skipped, alpha, beta)
                        )
                    break
        else:
            value = float("inf")
            for child in range(2):
                value = min(
                    value,
                    visit(depth + 1, index * 2 + child, True, alpha, beta),
                )
                beta = min(beta, value)
                if alpha >= beta:
                    skipped = (2 ** (target_depth - depth - 1)) * (1 - child)
                    pruned += skipped
                    if skipped:
                        trace.append(
                            "PRUNE remaining child of MIN node {}: {} leaf/leaves "
                            "(alpha={} >= beta={})".format(index, skipped, alpha, beta)
                        )
                    break

        trace.append(
            "{} node {} returns {}".format("MAX" if max_turn else "MIN", index, value)
        )
        return int(value)

    value = visit(0, 0, True, float("-inf"), float("inf"))
    return Result(value, count, pruned, trace)


def tree_levels(scores: List[int], target_depth: int) -> List[List[int]]:
    levels = [list(scores)]
    for node_depth in range(target_depth - 1, -1, -1):
        children = levels[0]
        parents = []
        for index in range(0, len(children), 2):
            pair = children[index : index + 2]
            parents.append(max(pair) if node_depth % 2 == 0 else min(pair))
        levels.insert(0, parents)
    return levels


def run_case(label: str, scores: List[int], depth: int) -> Tuple[Result, Result]:
    plain = minimax(scores, depth)
    pruned = alpha_beta(scores, depth)
    levels = tree_levels(scores, depth)
    print("{}:".format(label))
    for level, values in enumerate(levels):
        if level == depth:
            role = "TERMINAL"
        else:
            role = "MAX" if level % 2 == 0 else "MIN"
        print("  depth {} {} values: {}".format(level, role, values))
    print("  root child values: {}".format(levels[1] if depth else "single terminal"))
    print("  chosen root action: {}".format("left" if depth else "terminal"))
    print("  Minimax value/leaves: {}/{}".format(plain.value, plain.evaluated_leaves))
    print("  Alpha-beta value/leaves: {}/{}".format(pruned.value, pruned.evaluated_leaves))
    print("  alpha-beta pruned leaves: {}".format(pruned.pruned_leaves))
    print("  alpha-beta trace:")
    for entry in pruned.trace:
        print("    " + entry)
    return plain, pruned


def main() -> None:
    original, depth = prepare_tree([3, 5, 2, 9, 0, 7], padding_value=0)
    print("Manual tree: scores [3, 5, 2, 9, 0, 7], padded with 0 to {} leaves.".format(len(original)))
    print("Padding is a stated example assumption for the manual's incomplete leaf list.")
    original_results = run_case("Original left-to-right branch order", original, depth)
    print()

    reordered = list(original)
    reordered[2], reordered[3] = reordered[3], reordered[2]
    reordered_results = run_case(
        "Reordered branches (swap utilities 2 and 9 within one MAX node)",
        reordered,
        depth,
    )
    print()
    print(
        "Summary: root value remains {} in both orders; alpha-beta leaves change "
        "from {} to {} (Minimax evaluates {} in either order).".format(
            original_results[0].value,
            original_results[1].evaluated_leaves,
            reordered_results[1].evaluated_leaves,
            original_results[0].evaluated_leaves,
        )
    )


if __name__ == "__main__":
    main()
