"""The arithmetic of the film, worked out and checked. A lighthouse numbered p flashes on beat n when p goes into n. python tools/plan.py"""
from math import prod, gcd
def primes(n): s = [True] * (n + 1); s[0:2] = [False, False]; [s.__setitem__(slice(i * i, None, i), [False] * len(range(i * i, n + 1, i))) for i in range(2, int(n ** 0.5) + 1) if s[i]]; return [i for i, x in enumerate(s) if x]
def build(n):
    """The lamplighters' rule: go from beat 2 on, and build a lighthouse wherever no lighthouse flashes."""
    L = []
    for b in range(2, n + 1):
        if not any(b % p == 0 for p in L): L.append(b)
    return L
TOWERS = primes(1327); ALL = prod(TOWERS); SIX = [2, 3, 5, 7, 11, 13]
lit = lambda n, L: [p for p in L if n % p == 0]
if __name__ == '__main__':
    assert build(1361) == primes(1361) and build(1361)[-2:] == [1327, 1361]; print('ok   the rule builds exactly the primes, up to 1,361')
    assert len(TOWERS) == 217; print('ok   217 lighthouses, the last number 1,327')
    assert all(lit(b, TOWERS) for b in range(1328, 1361)) and len(range(1328, 1361)) == 33 and not lit(1361, TOWERS); print('ok   beats 1,328 to 1,360 are 33 lit beats, and 1,361 is dark')
    assert max(b - a - 1 for a, b in zip(TOWERS, TOWERS[1:])) < 33; print('ok   no earlier stretch of lit beats was that long')
    assert [b for b in range(2, 14) if not lit(b, [p for p in SIX if p < b])] == SIX and lit(4, [2, 3]) == [2] and lit(6, [2, 3, 5]) == [2, 3] and lit(8, SIX) == [2] and lit(9, SIX) == [3] and lit(10, SIX) == [2, 5]; print('ok   beats 2 to 13: what the story says')
    T3 = [2, 3, 5]; assert next(b for b in range(2, 99) if not lit(b, T3)) == 7 and prod(T3) == 30 and lit(30, T3) == T3 and not lit(31, T3); print('ok   2, 3, 5: 7 is dark, all flash on 30, and 31 is dark')
    assert prod(SIX) == 30030 and lit(30030, SIX) == SIX and not lit(30031, SIX) and lit(30031, TOWERS) == [59, 509] and 59 * 509 == 30031; print('ok   six lighthouses: all on 30,030, none on 30,031, where 59 and 509 are seen')
    assert lit(ALL, TOWERS) == TOWERS and not lit(ALL + 1, TOWERS) and len(str(ALL)) == 566; print('ok   all 217 flash on a beat with 566 digits, and the next beat is dark')
    for extra in (1361, 1367): L = TOWERS + ([1361] if extra == 1361 else [1361, 1367]); N = prod(L); assert lit(N, L) == L and not lit(N + 1, L)
    print('ok   the same with 218 and 219'); assert len(set(TOWERS)) == 217 and all(p >= 2 for p in TOWERS); print('ok   no lighthouse flashes on two beats in a row')
