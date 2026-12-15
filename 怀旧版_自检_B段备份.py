#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
怀旧版自检：出单同时把校验结果一起打出来，不靠人记规则。
用法：
  python3 怀旧版_自检.py --ratio 3.47 --rank 15 --adj 5.8
  python3 怀旧版_自检.py --p 60.9 22.6 16.5      # 直接给三端概率
"""
import argparse, math

# H 曲线：按口径 §3.3 原表逐箱定义 (赔率下限, 赔率上限, 箱内左端H, 箱内右端H)
# 箱界处的跳变是分箱取中位固有效应，按"中枢落在哪箱"取值，不在箱界做平滑
H_BOX = [(0, 1.40, 3.50, 3.50), (1.40, 1.60, 3.50, 3.60), (1.60, 1.90, 3.60, 4.20),
         (1.90, 2.15, 4.20, 4.45), (2.15, 2.45, 4.45, 4.50), (2.45, 2.80, 4.50, 4.65),
         (2.80, 3.20, 4.65, 5.00), (3.20, 3.65, 5.00, 5.50), (3.65, 4.20, 5.00, 5.00),
         (4.20, 4.90, 6.00, 6.50), (4.90, 6.00, 6.30, 6.40), (6.00, 7.50, 6.40, 7.30),
         (7.50, 99, 7.30, 7.30)]
# (下限赔率, 上限赔率, 该档实测端点数) —— 端点数 <6 的档标"薄"
H_SAMPLE = [(0, 1.40, 3), (1.40, 1.60, 2), (1.60, 1.90, 5), (1.90, 2.15, 14),
            (2.15, 2.45, 16), (2.45, 2.80, 7), (2.80, 3.20, 44), (3.20, 3.65, 18),
            (3.65, 4.20, 3), (4.20, 4.90, 6), (4.90, 6.00, 2), (6.00, 7.50, 0), (7.50, 99, 3)]
K = 0.8778 / 0.93


def h_of(o):
    for lo, hi, a, b in H_BOX:
        if lo <= o < hi:
            if hi == a or b == a:
                return a
            return a + (b - a) * (o - lo) / (hi - lo)
    return 7.30


def sample_of(o):
    for lo, hi, n in H_SAMPLE:
        if lo <= o < hi:
            return n
    return 0


# p 带半宽（pp，按九月实测各 p 档中位）——复刻口径，2026-12-02 起主用
PP = [(0, 20, 0.95), (20, 30, 1.39), (30, 40, 1.49), (40, 50, 1.82), (50, 60, 1.90), (60, 101, 2.18)]  # 2026-12-02 主任裁定：档位中位 ×0.95


def pp_of(p):
    for lo, hi, d in PP:
        if lo <= p < hi:
            return d
    return 2.29


def band(p):
    """第一版口径：H 相对半宽（2026-12-02 主任裁定回归首版，Δ 表停用）"""
    o = 0.93 / (p / 100.0)
    h = h_of(o)
    return o, o * (1 - h / 100.0), o * (1 + h / 100.0), h, sample_of(o)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ratio", type=float)
    ap.add_argument("--rank", type=float, default=0)
    ap.add_argument("--adj", type=float, default=0.0)
    ap.add_argument("--p", nargs=3, type=float)
    a = ap.parse_args()

    if a.p:
        pm, pp, pk = a.p
        src = "直接给 p"
    else:
        pm = 6.836 * math.log(a.ratio) + 0.431 * a.rank + 40.12 + a.adj
        pp = 12.834 + 0.830 * pm - 0.011 * pm * pm
        pk = 100 - pm - pp
        src = "公式"
    s = pm + pp + pk

    print("=" * 58)
    print("怀旧版自检 ｜ %s" % src)
    print("-" * 58)
    print("p：主 %.1f%%  平 %.1f%%  客 %.1f%%   Σ=%.1f%%" % (pm, pp, pk, s))
    print("-" * 58)
    print("%-6s %-16s %-16s %-7s %-6s" % ("端口", "93.00% 轨", "87.78% 轨", "半宽%", "H样本"))
    warn = []
    for name, p in (("主胜", pm), ("平局", pp), ("客胜", pk)):
        o, lo, hi, dp, n = band(p)
        print("%-6s %-16s %-16s %-7.2f %-6s"
              % (name, "%.2f ~ %.2f" % (lo, hi), "%.2f ~ %.2f" % (lo * K, hi * K), dp, n))
        if n < 6:
            warn.append("%s 端 H=%.2f%% 取自 %d 个端点的薄档，宽度可能偏" % (name, dp, n))
    print("-" * 58)
    print("λ = 2.70（基准线，不参与定价）")
    ok = True
    if abs(s - 100) > 0.5:
        print("✗ 校验失败：三端 Σ=%.1f，偏离 100 超过 0.5" % s)
        ok = False
    if min(pm, pp, pk) <= 0:
        print("✗ 校验失败：出现非正概率")
        ok = False
    if ok:
        print("✓ 三端 Σ 闭合")
    print("✓ 第二轨 = 第一轨 × %.6f（端点不重算）" % K)
    for w in warn:
        print("△ " + w)
    print("=" * 58)


if __name__ == "__main__":
    main()
