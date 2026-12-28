"""The moments that pictures and sounds share: when the ship jumps, when a lighthouse is built, when lamps flash. python tools/events.py checks them against the arithmetic."""
import timing as T, plan as PL
from timing import w, nth, L, E_, AT, FLASH, AGAIN
# the first road: (time, stop) and when each lighthouse stands
HOPS = [(w('d1', 'beat') - 0.10, 1), (nth('d2', '2', 0) - 0.05, 2), (nth('d3', '3', 0) - 0.05, 3), (w('d4', 'four') - 0.05, 4), (w('d5', 'five') - 0.05, 5), (w('d5', 'six') - 0.05, 6), (w('d5', 'seven') - 0.05, 7), (w('d5', 'eight') - 0.10, 8), (w('d5', 'nine') - 0.05, 9), (w('d5', '10') + 0.05, 10), (w('d5', '11') - 0.10, 11), (AT['primes'] + 0.45, 12), (AT['primes'] + 1.35, 13)]
BUILT = {2: nth('d2', 'built', 0) + 0.35, 3: w('d3', 'built') + 0.15, 5: nth('d5', 'lighthouse', 0) - 0.10, 7: nth('d5', 'lighthouse', 1) - 0.10, 11: AT['primes'] - 0.35, 13: w('d6', 'build') + 0.15}
SAID = {2: nth('d2', '2', 2), 4: w('d2', '4'), 6: w('d2', '6'), 8: w('d2', '8')}          # "two, four, six, eight"
NAMES = {p: w('d6', k) for p, k in ((2, 'two'), (3, 'three'), (5, 'five'), (7, 'seven'), (11, '11'), (13, '13'))}
THREE = [nth('c2', 'flash', i) + 0.05 for i in range(3)]          # number three flashes
GAP = [(w('e2', 'stopped') + 0.1, 0), (w('e2', '10') + 0.10, 10), (w('e2', '20') + 0.10, 20), (w('e2', '33') + 0.10, 33)]
TWOS, THREES, FIVES = (nth('f6', 'count', 0), nth('f6', '30', 1) + 0.15), (nth('f6', 'count', 1), nth('f6', '30', 2) + 0.15), (nth('f6', 'count', 2), nth('f6', '30', 3) + 0.15)
ALL30 = w('f6', 'flashes') + 0.10
TIMES6 = [(w('g1', 'two'), 2), (w('g1', 'three'), 3), (w('g1', 'five'), 5), (w('g1', 'seven'), 7), (w('g1', '11'), 11), (w('g1', '13'), 13)]
ALL6 = w('g1', 'flash') + 0.05
BIG = w('g6', 'flash') + 0.05
BEAT = 0.60          # the pace of the last count
def left(t):
    """How many beats before the great flash (0: the flash; below 0: after it)."""
    import math; return math.ceil((FLASH - t) / BEAT - 1e-9)
if __name__ == '__main__':
    v = [a for a, _ in HOPS]; assert v == sorted(v) and [n for _, n in HOPS] == list(range(1, 14)); assert list(BUILT) == PL.SIX
    for p, a in BUILT.items(): h = dict((n, x) for x, n in HOPS); assert a > h[p] and (p == 13 or a < h[p + 1] + 0.01), (p, a, h[p])
    print('ok   every lighthouse is built after the ship reaches its beat and before the next one'); print('flash %.1f' % FLASH, 'again', ['%.1f' % a for a in AGAIN], 'gap', GAP)
