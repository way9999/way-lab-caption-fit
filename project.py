"""Wrap one caption, minimizing line count and squared unused display cells."""
import unicodedata
import argparse
import json
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def count(value, minimum=0):
    return type(value) is int and value >= minimum


def cells(word):
    return sum(2 if unicodedata.east_asian_width(c) in 'WF' else 1
               for c in word if not unicodedata.category(c).startswith('M'))


def solve(data):
    text, width, limit = data['text'], data['width'], data['max_lines']
    require(isinstance(text, str) and count(width, 1) and count(limit, 1), 'text and positive limits required')
    words = text.split(' ')
    require(text.isprintable() and all(words), 'use one ASCII space between nonempty words')
    widths = [cells(word) for word in words]
    if max(widths) > width:
        return dict(baseline=None, candidate=None)
    n = len(words)

    def breaks(i):
        used = -1
        for j in range(i, n):
            used += widths[j] + 1
            if used > width:
                break
            yield j + 1, (width - used) ** 2

    greedy, optimal = [None] * n, [None] * (n + 1)
    optimal[n] = (0, 0, n)
    for i in reversed(range(n)):
        for j, penalty in breaks(i):
            greedy[i] = j
            lines, slack, _ = optimal[j]
            proposal = (1 + lines, penalty + slack, j)
            if optimal[i] is None or proposal < optimal[i]:
                optimal[i] = proposal
    if optimal[0][0] > limit:
        return dict(baseline=None, candidate=None)

    def wrap(exact):
        i, lines, slack = 0, [], 0
        while i < n:
            j = optimal[i][2] if exact else greedy[i]
            line = ' '.join(words[i:j])
            lines.append(line)
            slack += (width - cells(line)) ** 2
            i = j
        return dict(lines=lines, objective=[len(lines), slack])

    return dict(baseline=wrap(False), candidate=wrap(True))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='UTF-8 JSON file')
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding='utf-8-sig'))
        require(isinstance(data, dict), 'expected an input object')
        result = solve(data)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.error(f'invalid input: {exc}')
    print(json.dumps(result, indent=2))
