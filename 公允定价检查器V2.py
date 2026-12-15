#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
公允定价检查器 V2.6.1 · 九月初双轨 + 三端联动微调（甲方案）
=========================================================
口径（2026-11-07 用户裁定）：
  V2.6   ：δ 单端改为三端联动（Δ主+Δ平+Δ客 = 0，单项 ≤2.5pp，合计 ≤5pp），平局参与修正
  V2.6.1 ：E 曲线中段 2.55~3.50 由 2.94~2.97 抬到 3.20（用户裁定"甲"），深盘 4.13 / 6.00 不动
  第一步 中枢 = 市场去水概率 → 目标返还率 ÷ p      ← 锚点固定 87.78%，市场返奖率只作折算
  第二步 修正 = 三端联动 Δ（单位 pp，Δ主+Δ平+Δ客 = 0）
                 · 单项 |Δ| ≤ 2.5pp
                 · 三端合计 |Δ| ≤ 5.0pp
                 · 平局参与联动（V2.3 起冻结平局的做法作废，回归 V2.0 三端微调）
                 · 三种证据才允许给平局 Δ：平局题材 / 双方攻防哑火 / 平局显著偏离联赛均值
  第三步 宽度 = e 九月初双轨（默认）/ d 10-09 曲线 / s 9-23 宽档 / 9 九月底固定 ±2.62%
  铁律：目标返还率恒 87.78%，任何 Δ 加总为零，不得借调整动摇返还率

  竞彩的角色（硬约束）：只在交付后做偏差对照、或未开售时拒绝入场。
  竞彩报价不得进入中枢、不得进入 Δ 的推导、不得用于反推参数。

用法：
  python3 公允定价检查器V2.py --odds 12.50 5.80 1.25
  python3 公允定价检查器V2.py --odds 2.12 3.66 3.40 --adj +1.0 +2.5 -3.5
  python3 公允定价检查器V2.py --odds 2.12 3.66 3.40 --adj +1.0 +2.5 -3.5 --width s
  python3 公允定价检查器V2.py --self-test
"""
import argparse, sys

PAYOUT = 0.8778          # 固定返还率：87.78%（9 月式开法 + 87.78% 折算）
PAYOUT_LO, PAYOUT_HI = 0.8758, 0.8798    # 87.58% ~ 87.98%
TOL = 0.0020             # 返还率容差 ±0.20pp
ADJ_CAP = 5.0
ADJ_ITEM_CAP = 2.5
DELTA_CAP = 3.0          # δ 上限 ±3.0pp（C 方案硬顶）

# D 曲线：由 9 月 39 个区间 + 10-09 段 51 个区间（共 90 条）分桶中位拟合
KNOTS_D = [
    (1.40, 3.50),
    (1.75, 3.20),
    (2.55, 2.75),
    (3.50, 3.05),
    (4.15, 4.30),
    (5.85, 5.40),
    (7.50, 6.00),
]

# S 曲线：由 9-14 / 9-23 实测 9 个区间（27 个端口，均值 4.73%）拟合，单调不外扩
KNOTS_S = [
    (1.40, 4.10),
    (1.75, 4.05),
    (2.55, 4.30),
    (3.50, 4.90),
    (4.15, 5.10),
    (5.85, 5.80),
    (7.50, 6.00),
]

# E 曲线：9 月初（9-05~9-11）48 端口分桶中位，锚点=93% 基准双轨，深盘封顶 6.0
# V2.6.1 修订（2026-11-07 用户裁定"甲"）：中段低谷 2.55~3.50 由 2.97/2.94 抬到 3.20，
#   理由：九月 48 端口均值 3.39%、中位 3.12%，而旧曲线在 2.0~3.6 密集区压到 2.94~2.97，
#   致今日 8 场 24 端均值仅 3.05%，比九月收紧约 0.3pp。深盘（≤1.40 / ≥5.85）不变。
KNOTS_E = [
    (1.40, 4.13),
    (1.75, 3.47),
    (2.55, 3.20),
    (3.50, 3.20),
    (4.15, 3.96),
    (5.85, 6.00),
    (7.50, 6.00),
]

KNOTS = KNOTS_E
PROFILE = "e"
RATE_9 = 2.62            # 9 月底实测（24 端口，1.56%~3.70%，均值 2.63%）
PAYOUT_93 = 0.9300       # 双轨第一轨：93% 基准


def use_width(profile):
    global KNOTS, PROFILE
    if profile == "d":
        KNOTS, PROFILE = KNOTS_D, "d"
    elif profile == "s":
        KNOTS, PROFILE = KNOTS_S, "s"
    elif profile == "e":
        KNOTS, PROFILE = KNOTS_E, "e"
    elif profile == "9":
        PROFILE = "9"
    else:
        raise ValueError("宽度口径只能是 d / s / e / 9")


def half_rate(centre):
    if PROFILE == "9":
        return RATE_9
    if centre <= KNOTS[0][0]:
        return KNOTS[0][1]
    if centre >= KNOTS[-1][0]:
        return KNOTS[-1][1]
    for i in range(len(KNOTS) - 1):
        x0, y0 = KNOTS[i]
        x1, y1 = KNOTS[i + 1]
        if x0 <= centre <= x1:
            return y0 + (y1 - y0) * (centre - x0) / (x1 - x0)
    return KNOTS[-1][1]


def band(centre):
    h = half_rate(centre) / 100.0 * centre
    return round(centre - h, 2), round(centre + h, 2), h


def apply_delta(p, delta):
    """δ（百分点，正=利多主队）：只移动主客比，平局概率保持不动，加总仍为 1。"""
    if abs(delta) > DELTA_CAP + 1e-9:
        raise ValueError("δ 不得超过 ±{:.1f}pp，实际 {:+.2f}".format(DELTA_CAP, delta))
    p1, px, p2 = p
    s = p1 + p2
    q1, q2 = p1 / s, p2 / s
    q1n, q2n = q1 * (1 + delta / 100.0), q2 * (1 - delta / 100.0)
    t = q1n + q2n
    q1n, q2n = q1n / t, q2n / t
    return [q1n * s, px, q2n * s]


def price(odds, adj=(0.0, 0.0, 0.0), payout=PAYOUT, delta=0.0, verbose=True):
    if len(odds) != 3:
        raise ValueError("需要三项赔率")
    if abs(sum(adj)) > 1e-9:
        raise ValueError("三端修正必须加总为零，实际 {:.4f}".format(sum(adj)))
    if max(abs(a) for a in adj) > ADJ_ITEM_CAP + 1e-9:
        raise ValueError("单项修正不得超过 ±{:.1f}pp".format(ADJ_ITEM_CAP))
    if sum(abs(a) for a in adj) > ADJ_CAP + 1e-9:
        raise ValueError("三端修正合计不得超过 ±{:.1f}pp".format(ADJ_CAP))
    if abs(delta) > 1e-9 and any(abs(a) > 1e-9 for a in adj):
        raise ValueError("三端联动 Δ 与旧 δ 不得同时使用（同一场只允许一种修正机制）")

    # 市场去水
    raw = [1.0 / o for o in odds]
    s = sum(raw)
    p_mkt = [r / s for r in raw]
    pay_mkt = 1.0 / s

    # 基本面微调（pp，加总为零）
    p = [pi + a / 100.0 for pi, a in zip(p_mkt, adj)]
    if any(x <= 0 for x in p):
        raise ValueError("修正后概率出现非正值")

    # C 方案：δ 修正（移动主客比，平局不动）
    p_raw = list(p)
    if abs(delta) > 1e-9:
        p = apply_delta(p, delta)

    # 中枢 = payout / p   （等价于 市场赔率 × payout ÷ 市场返还率）
    centres = [payout / pi for pi in p]
    factor = payout / pay_mkt

    inv = sum(1.0 / c for c in centres)
    pay_out = 1.0 / inv
    tol = TOL if abs(payout - PAYOUT) < 1e-9 else 0.0030
    if abs(pay_out - payout) > tol + 1e-9:
        raise ValueError("返还率 {:.4f} 偏离目标 {:.4f} 超过 ±{:.4f}".format(pay_out, payout, tol))

    rows = []
    for name, mkt, pp, c in zip(("主胜", "平局", "客胜"), odds, p, centres):
        lo, hi, h = band(c)
        rows.append(dict(name=name, mkt=mkt, p=pp, centre=c, lo=lo, hi=hi,
                         h=h, r=half_rate(c)))

    if verbose:
        print("目标返还率 {:.2f}%（市场 {:.2f}%  → 折算系数 {:.4f}  → 倒数和 {:.4f}）".format(
            payout * 100, pay_mkt * 100, factor, inv))
        if any(abs(x) > 1e-9 for x in adj):
            print("三端联动 Δ {:+.2f}/{:+.2f}/{:+.2f}pp（加总 {:.4f}，单项上限 ±{:.1f}pp）".format(
                adj[0], adj[1], adj[2], sum(adj), ADJ_ITEM_CAP))
            print("  概率 {:.2f}%→{:.2f}%  {:.2f}%→{:.2f}%  {:.2f}%→{:.2f}%".format(
                p_mkt[0] * 100, p[0] * 100, p_mkt[1] * 100, p[1] * 100,
                p_mkt[2] * 100, p[2] * 100))
        if abs(delta) > 1e-9:
            print("δ {:+.2f}pp（利多{}）  →  主胜 {:.2f}%→{:.2f}%  平局 {:.2f}%→{:.2f}%  客胜 {:.2f}%→{:.2f}%".format(
                delta, "主队" if delta > 0 else "客队",
                p_raw[0] * 100, p[0] * 100, p_raw[1] * 100, p[1] * 100,
                p_raw[2] * 100, p[2] * 100))
        print("宽度口径：{}".format({"s":"9月 S 曲线（4.1~5.9%）","9":"9月底定档（固定 ±2.62%）","d":"现行 D 曲线（3.0~3.2%）","e":"9月初双轨（2.9~4.1%，深盘封顶 6.0%）"}[PROFILE]))
        print()
        print("{:<4} {:>8} {:>9} {:>9} {:>16} {:>7}".format(
            "位置", "市场", "去水概率%", "中枢", "区间", "半宽%"))
        for r in rows:
            print("{:<4} {:>8.2f} {:>9.3f} {:>9.3f} {:>16} {:>7.2f}".format(
                r["name"], r["mkt"], r["p"] * 100, r["centre"],
                "{:.2f} ~ {:.2f}".format(r["lo"], r["hi"]), r["r"]))
        print()
        print("末行：{:.2f} ~ {:.2f}  |  {:.2f} ~ {:.2f}  |  {:.2f} ~ {:.2f}".format(
            rows[0]["lo"], rows[0]["hi"], rows[1]["lo"], rows[1]["hi"],
            rows[2]["lo"], rows[2]["hi"]))
    return rows, pay_out


def self_test():
    use_width("d")   # 回放固定走 D 曲线，不受默认口径影响
    # 9月 39 条 + 10-09 51 条 = 90 条，回放 D 曲线
    sets = [
        # 09-11
        (10.40, 12.80), (5.10, 5.85), (1.17, 1.22), (5.40, 5.87), (4.59, 5.07), (1.34, 1.40),
        (1.43, 1.52), (3.81, 4.19), (5.43, 6.09), (2.50, 2.60), (3.45, 3.59), (2.44, 2.53),
        # 09-14
        (4.76, 5.33), (3.57, 3.86), (1.49, 1.60), (1.14, 1.22), (4.95, 6.19), (10.95, 14.76),
        (1.35, 1.47), (3.62, 3.90), (5.52, 6.29), (1.38, 1.48), (3.72, 4.10), (5.62, 6.19),
        (1.15, 1.25), (5.05, 5.91), (8.76, 10.28), (1.24, 1.33), (4.19, 4.67), (8.38, 9.71),
        # 09-23
        (2.30, 2.50), (2.88, 3.20), (2.75, 3.05), (1.40, 1.52), (3.90, 4.30), (4.80, 5.40),
        (2.45, 2.65), (3.10, 3.45), (2.50, 2.70),
        # 10-09
        (4.35, 4.70), (3.95, 4.30), (1.45, 1.56), (1.38, 1.49), (4.20, 4.55), (5.80, 6.40),
        (2.68, 2.81), (3.35, 3.50), (2.37, 2.50), (1.58, 1.68), (3.80, 4.05), (4.20, 4.60),
        (2.48, 2.61), (3.20, 3.36), (2.41, 2.54), (2.70, 2.83), (3.10, 3.25), (2.30, 2.43),
        (1.35, 1.44), (4.10, 4.45), (6.40, 7.00), (1.79, 1.91), (3.42, 3.62), (3.75, 4.05),
        (1.58, 1.69), (3.48, 3.72), (3.98, 4.32), (2.12, 2.25), (3.45, 3.65), (2.80, 2.98),
        (8.20, 8.90), (4.40, 4.90), (1.22, 1.30), (2.68, 2.82), (3.30, 3.50), (2.22, 2.36),
        (1.43, 1.54), (3.75, 4.05), (5.60, 6.20), (1.41, 1.50), (3.65, 3.90), (5.90, 6.40),
        (1.37, 1.48), (3.95, 4.30), (6.20, 6.80), (8.20, 9.00), (4.80, 5.30), (1.26, 1.34),
        (1.38, 1.50), (4.00, 4.40), (5.80, 6.50),
    ]
    errs = []
    for lo, hi in sets:
        c = (lo + hi) / 2.0
        _, _, h = band(c)
        errs.append((abs(h - (hi - lo) / 2.0), c, (hi - lo) / (lo + hi) * 100))
    errs.sort(reverse=True)
    print("回放 {} 个区间（9月 + 10-09）：端点残差 平均 {:.4f}  中位 {:.4f}".format(
        len(errs), sum(e[0] for e in errs) / len(errs),
        sorted(e[0] for e in errs)[len(errs) // 2]))
    print("残差最大 3 条（异常样本，由 93% 宽区间折算而来，任何平滑曲线都盖不住）：")
    for d, c, r in errs[:3]:
        print("   中枢 {:.3f}  r={:.2f}%  残差 {:.3f}".format(c, r, d))
    print("\n=== 对照：卡萨皮亚 vs 波尔图（9 月原始市场 12.50 / 5.80 / 1.25）===")
    print("\n[9 月当时实际开出]  10.40~12.80 / 5.10~5.85 / 1.17~1.22   (实际返还率 90.44%)")
    print("\n[V2.2 正式口径：固定 87.78%]")
    price((12.50, 5.80, 1.25))
    print("\n[仅作对照：88.56% 档]")
    price((12.50, 5.80, 1.25), payout=0.8856)

    print("\n=== 甲方案回放：九月两场（Δ 由基本面推，先推后对，竞彩不进公式）===")
    cases = [
        ("赫塔费-塞尔塔 09-07", (2.746, 3.213, 3.081), (-1.25, 2.50, -1.25),
         (2.34, 2.65, 3.08), "两队三轮各进1球、塞尔塔客场两连0-0、保级卡位互相保守 → Δ平 满格 +2.5"),
        ("蔚山-首尔 09-08", (3.510, 3.758, 2.228), (1.00, -2.00, 1.00),
         (3.21, 3.52, 1.88), "榜首大战、首尔27轮53球、蔚山主场6胜1平6负平局少 → Δ平 −2.0"),
    ]
    for name, o93, adj, jc, why in cases:
        r_adj, pay_adj = price(o93, adj, 0.8856, verbose=False)
        r_mir, pay_mir = price(o93, (0, 0, 0), 0.8856, verbose=False)
        print("\n[{}]  {}".format(name, why))
        print("  甲·88.56   {:>6.3f} / {:>6.3f} / {:>6.3f}".format(
            r_adj[0]["centre"], r_adj[1]["centre"], r_adj[2]["centre"]))
        print("  镜像·88.56 {:>6.3f} / {:>6.3f} / {:>6.3f}".format(
            r_mir[0]["centre"], r_mir[1]["centre"], r_mir[2]["centre"]))
        print("  竞彩       {:>6.2f} / {:>6.2f} / {:>6.2f}".format(*jc))
        d_adj = [(a["centre"] - j) / j * 100 for a, j in zip(r_adj, jc)]
        d_mir = [(m["centre"] - j) / j * 100 for m, j in zip(r_mir, jc)]
        print("  偏差(甲)   {:+.1f}% / {:+.1f}% / {:+.1f}%".format(*d_adj))
        print("  偏差(镜像) {:+.1f}% / {:+.1f}% / {:+.1f}%".format(*d_mir))
        assert abs(pay_adj - 0.8856) < 1e-6 and abs(pay_mir - 0.8856) < 1e-6
    print("\n[返还率铁律自检] 上述全部案例返还率恒为 88.56%（同等折算到 87.78% 后偏离为零）")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--odds", nargs=3, type=float)
    ap.add_argument("--adj", nargs=3, type=float, default=[0.0, 0.0, 0.0])
    ap.add_argument("--delta", type=float, default=0.0)
    ap.add_argument("--width", choices=["d", "s", "e", "9"], default="e")
    ap.add_argument("--dual", action="store_true", help="同时输出 93%% 基准轨与 87.78%% 折算轨")
    ap.add_argument("--payout", type=float, default=PAYOUT)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    use_width(a.width)
    if a.self_test:
        self_test()
    elif a.odds:
        try:
            if a.dual:
                print("=== 第一轨：93% 基准 ===")
                price(tuple(a.odds), tuple(a.adj), PAYOUT_93, a.delta)
                print()
                print("=== 第二轨：87.78% 折算（系数 {:.4f}）===".format(PAYOUT / PAYOUT_93))
                price(tuple(a.odds), tuple(a.adj), PAYOUT, a.delta)
            else:
                price(tuple(a.odds), tuple(a.adj), a.payout, a.delta)
        except ValueError as e:
            print("阻断：", e)
            sys.exit(1)
    else:
        ap.print_help()
