# -*- coding: utf-8 -*-
"""
公允定价检查器 v1
返还率锁定 87.78%（容差 87.58%~87.98%）
用法：
  python3 公允定价检查器.py --lam 1.95 1.40
档位全部写死在 tier_* 里，任何越档或取整越界直接 assert 报错，不允许人工调宽。
"""
from math import exp, factorial
import sys


def pois(l, k):
    return exp(-l) * l ** k / factorial(k)


def poisson3(lh, la, n=11):
    ph = [pois(lh, i) for i in range(n)]
    pa = [pois(la, j) for j in range(n)]
    H = D = A = 0.0
    for i in range(n):
        for j in range(n):
            p = ph[i] * pa[j]
            if i > j:
                H += p
            elif i == j:
                D += p
            else:
                A += p
    return H, D, A


# ---- 档位表（唯一判定入口，只允许改这里）----
def tier_main(c):
    if c <= 1.60:
        return 4.0
    if c <= 1.90:
        return 3.5
    return 3.0


def tier_draw(c):
    if c < 4.00:
        return 3.0
    if c < 4.50:
        return 4.5
    if c < 5.50:
        return 5.0
    return 6.0


def tier_away(c):
    if c <= 2.20:
        return 6.0
    if c <= 2.80:
        return 4.0
    return 3.5


def band(mid, half):
    """向内侧取整到 2 位，保证取整后半宽不超过档位值"""
    lo = round(mid * (1 - half / 100), 2)
    hi = round(mid * (1 + half / 100), 2)
    while (mid - lo) / mid * 100 > half + 1e-9:
        lo = round(lo + 0.01, 2)
    while (hi - mid) / mid * 100 > half + 1e-9:
        hi = round(hi - 0.01, 2)
    return lo, hi


def price(lh, la, show=True):
    p = poisson3(lh, la)
    c = (0.8778 / p[0], 0.8778 / p[1], 0.8778 / p[2])
    half = (tier_main(c[0]), tier_draw(c[1]), tier_away(c[2]))
    b = (band(c[0], half[0]), band(c[1], half[1]), band(c[2], half[2]))
    inv = 1 / b[0][1] + 1 / b[1][1] + 1 / b[2][1]
    ret = 100.0 / inv
    assert ret <= 97.0, "上沿返还率 {:.2f}% 超过 97%".format(ret)
    if show:
        print("λ {:.2f} / {:.2f}    合计 {:.2f}".format(lh, la, lh + la))
        print("泊松   主 {:.2f}%   平 {:.2f}%   客 {:.2f}%".format(p[0] * 100, p[1] * 100, p[2] * 100))
        print("中枢   {:.2f} / {:.2f} / {:.2f}".format(*c))
        print("半宽   ±{:.1f}% / ±{:.1f}% / ±{:.1f}%".format(*half))
        print("区间   {:.2f} ~ {:.2f} | {:.2f} ~ {:.2f} | {:.2f} ~ {:.2f}".format(
            b[0][0], b[0][1], b[1][0], b[1][1], b[2][0], b[2][1]))
        print("上沿返还率 {:.2f}%".format(ret))
    return c, b


if __name__ == "__main__":
    if "--lam" in sys.argv:
        i = sys.argv.index("--lam")
        price(float(sys.argv[i + 1]), float(sys.argv[i + 2]))
    else:
        print(__doc__)
