#!/usr/bin/env python3
"""九月原文版开盘区间计算器。

中枢赔率 = R / p        （R 为返还率小数，p 为该端概率小数）
区间 = 中枢 * (1 ± r/100)

宽度 r 手选，逐端独立取，三轨共用同一组 r。
脚本不替你定 r —— 只报该端所属带、校验是否落在实测区间内。

用法：
    python3 calc_range.py --p 63 21 16                    # 只报三端所属带与可取值范围
    python3 calc_range.py --p 63 21 16 --r 4.2 5.1 6.8    # 三轨全出
    python3 calc_range.py --p 63 21 16 --r 4.2 5.1 6.8 --rail 93
"""

import argparse
import sys

# 三轨：93 基准 / 88.56（×0.9523）/ 87.78（×0.943871）
RAILS = [
    ("93.00", 0.9300),
    ("88.56", 0.8856),
    ("87.78", 0.8778),
]

# 九月原文宽度：按 134 场 402 端实测分位数重定，四段
# (下界含, 上界不含, 区间下限, 区间上限, 实测说明)
BANDS = [
    (0.00, 2.00, 2.5, 4.5, "短赔 │ P10~P90 2.80~4.20 │ 中位 3.40 │ 61 端"),
    (2.00, 6.00, 2.2, 5.5, "中赔 │ P10~P90 2.30~5.20 │ 中位 3.70 │ 319 端"),
    (6.00, 9.00, 2.5, 6.0, "6~9 │ P10~P90 2.56~6.02 │ 中位 3.50 │ 17 端"),
    (9.00, 99.0, 7.0, 15.0, "超长 │ P10~P90 7.40~14.00 │ 中位 8.00 │ 5 端"),
]

LABELS = ("主胜", "平局", "客胜")


def band_of(odds: float):
    for lo, hi, rlo, rhi, note in BANDS:
        if lo <= odds < hi:
            return rlo, rhi, note
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description="九月原文版开盘区间计算器")
    ap.add_argument("--p", nargs=3, type=float, required=True, metavar=("主", "平", "客"),
                    help="三端概率，整数百分数，必须加总 100")
    ap.add_argument("--r", nargs=3, type=float, metavar=("主", "平", "客"),
                    help="三端宽度，百分数手选，范围为该端所属带。不给则只报带位")
    ap.add_argument("--rail", default="all",
                    help="返还率轨：93 / 88.56 / 87.78 / all（默认 all）")
    args = ap.parse_args()

    probs = args.p
    total = sum(probs)
    if abs(total - 100.0) > 0.01:
        print(f"[错误] 三端概率加总 {total}，必须等于 100", file=sys.stderr)
        return 2
    if any(p <= 0 for p in probs):
        print("[错误] 概率必须为正数", file=sys.stderr)
        return 2

    base_od = [0.9300 / (p / 100.0) for p in probs]

    if args.r is None:
        print(f"中枢概率：{probs[0]:g} / {probs[1]:g} / {probs[2]:g}")
        print()
        print("93 轨中枢与所属宽度带：")
        for lab, o in zip(LABELS, base_od):
            b = band_of(o)
            if b is None:
                print(f"  {lab} {o:.4f} → 超出 0 ~ 99，无口径")
            else:
                print(f"  {lab} {o:.4f} → {b[2]}")
        print()
        print("宽度 r 由你按当场的确定性在带内取，逐端独立，不取中位数。")
        print("填好后再跑：--r 主 平 客")
        return 4

    rs = list(args.r)
    for lab, r, o in zip(LABELS, rs, base_od):
        if not (1.0 <= r <= 20.0):
            print(f"[错误] {lab} 宽度 {r}% 离谱，宽度应在 1 ~ 20 之间", file=sys.stderr)
            return 2
        b = band_of(o)
        if b is None:
            print(f"[提示] {lab} 中枢 {o:.4f} 超出 0 ~ 99", file=sys.stderr)
            continue
        rlo, rhi = b[0], b[1]
        if not (rlo <= r <= rhi):
            print(
                f"[提示] {lab} 中枢 {o:.4f} 属{b[2]}，手选 {r:.2f}% 在带外。"
                f"原文同一带能差一倍，可放行，但请确认是有意的。",
                file=sys.stderr,
            )

    if args.rail.lower() == "all":
        rails = RAILS
    else:
        rails = [x for x in RAILS if x[0] == args.rail or f"{float(x[0]):g}" == args.rail]
        if not rails:
            print(f"[错误] 未知返还率轨 {args.rail}，可选 93 / 88.56 / 87.78 / all", file=sys.stderr)
            return 2

    print(f"中枢概率：{probs[0]:g} / {probs[1]:g} / {probs[2]:g}")
    print(f"手选宽度 r：{' / '.join(f'{r:.2f}%' for r in rs)}")
    print()

    for name, R in rails:
        c = [R / (p / 100.0) for p in probs]
        lo = [x * (1 - r / 100) for x, r in zip(c, rs)]
        hi = [x * (1 + r / 100) for x, r in zip(c, rs)]
        print(f"返还率 {name}%")
        print("  中枢：" + " / ".join(f"{x:.4f}" for x in c))
        print("  区间：" + " / ".join(f"{a:.2f} ~ {b:.2f}" for a, b in zip(lo, hi)))
        print()

    return 0


if __name__ == "__main__":
    sys.exit(main())