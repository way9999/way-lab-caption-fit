"""Replay a greedy decision and compare the alternative to exhaustive search."""
import json
from pathlib import Path
from random import Random
from itertools import combinations
from unicodedata import category, east_asian_width


def sample(r):
    words = [r.choice(('a', 'one', '字幕', 'é', 'left', '測', 'go', '•')) for _ in range(r.randint(1, 8))]
    return dict(text=' '.join(words), width=r.randint(2, 14), max_lines=r.randint(1, 5))


def width(text):
    chars = [c for c in text if category(c)[0] != 'M']
    return len(chars) + sum(east_asian_width(c) in ('F', 'W') for c in chars)


def audit(d, plan, greedy):
    lines = plan['lines']
    check(0 < len(lines) <= d['max_lines'] and ' '.join(lines) == d['text'] and all(lines), 'text or lines')
    gaps = [d['width'] - width(line) for line in lines]
    check(min(gaps) >= 0, 'line overflow')
    if greedy:
        for gap, following in zip(gaps, lines[1:]):
            check(gap < 1 + width(following.split()[0]), 'premature break')
    return [len(lines), sum(x*x for x in gaps)]


def oracle(d):
    text = d['text']
    spaces = [i for i, c in enumerate(text) if c == ' ']
    for n in range(1, min(len(spaces)+1, d['max_lines'])+1):
        penalties = []
        for cuts in combinations(spaces, n-1):
            sizes = [width(text[a+1:b]) for a, b in zip((-1, *cuts), (*cuts, len(text)))]
            if max(sizes) <= d['width']:
                penalties.append(sum((d['width']-s)**2 for s in sizes))
        if penalties:
            return [n, min(penalties)]
    return None


def invalid(d):
    return dict(d, text='two  spaces')

from project import solve


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def evaluate(data):
    before = json.dumps(data, sort_keys=True)
    result = solve(data)
    check(json.dumps(data, sort_keys=True) == before, 'input was modified')
    best = oracle(data)
    for arm in ('baseline', 'candidate'):
        plan = result[arm]
        check((plan is None) == (best is None), 'wrong feasibility')
        if plan is not None:
            actual = audit(data, plan, arm == 'baseline')
            check(all(type(x) is int for x in plan['objective']) and actual == plan['objective'], 'wrong score')
            if arm == 'candidate':
                check(actual == best, f'{actual} differs from exhaustive {best} for {data}')
    return result, best


def main():
    example = json.loads(Path(__file__).with_name('example.json').read_text('utf-8'))
    result, best = evaluate(example)
    check(best < result['baseline']['objective'], 'example should change the decision')
    control = dict(text='字幕 A', width=6, max_lines=1)
    result, best = evaluate(control)
    check(result['baseline']['objective'] == best, 'tie control')
    check(evaluate(dict(text='too long', width=4, max_lines=1))[1] is None, 'infeasible caption')
    try:
        solve(invalid(example))
    except ValueError:
        pass
    else:
        raise AssertionError('malformed record accepted')
    rng = Random(917503)
    for _ in range(80):
        evaluate(sample(rng))
    print('OK: example, control, invalid input, 80 exhaustive comparisons')


if __name__ == '__main__':
    main()
