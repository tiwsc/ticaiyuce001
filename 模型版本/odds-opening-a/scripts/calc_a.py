#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A 版 · 2.61 开盘器（V3.0 pp 尺度口径）

链路：剔澳门取 13 家 → 逐家去水 → 等权均值归一 → 13 家 std（pp）
     → 半宽 = 1.5σ(主) / 1.0σ(平) / 1.5σ(客)，下限 0.60pp
     → 三轨 93 / 88.56 / 87.78 → 按 p±h 反算赔率上下限
     → Δ 三道硬闸 → 逐端判定

用法：
  python3 calc_a.py --odds odds.csv
  python3 calc_a.py --odds odds.csv --dmain -1.0 --ddraw 0 --daway 1.0
  python3 calc_a.py --odds odds.csv --ddof 0      # 标准差改总体口径

odds.csv 每行：机构,主,平,客
"""
import argparse
import sys

BAD = ["竞彩", "北单", "香港马会", "马会"]
TRACKS = [("93", 0.9300), ("88.56", 0.8856), ("87.78", 0.8778)]
FLOOR = 0.60


def load(path, drop):
    rows, dropped = [], []
    for line in open(path, encoding="utf-8-sig"):
        parts = [x.strip() for x in line.strip().split(",") if x.strip()]
        if len(parts) != 4:
            continue
        try:
            x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
        except ValueError:
            continue
        if parts[0] in drop:
            dropped.append(parts[0])
            continue
        rows.append((parts[0], x, y, z))
    return rows, dropped


def dewater(rows):
    out = []
    for n, x, y, z in rows:
        inv = 1 / x + 1 / y + 1 / z
        out.append((n, [100 / x / inv, 100 / y / inv, 100 / z / inv], 100 / inv))
    return out


def mean(v):
    return sum(v) / len(v)


def std(v, ddof):
    m = mean(v)
    return (sum((x - m) ** 2 for x in v) / (len(v) - ddof)) ** 0.5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--odds", required=True)
    ap.add_argument("--drop", default="澳门")
    ap.add_argument("--dmain", type=float, default=0.0)
    ap.add_argument("--ddraw", type=float, default=0.0)
    ap.add_argument("--daway", type=float, default=0.0)
    ap.add_argument("--ddof", type=int, default=1, choices=[0, 1])
    ap.add_argument("--nost", action="store_true")
    a = ap.parse_args()

    drop = [d.strip() for d in a.drop.split(",") if d.strip()]
    rows, dropped = load(a.odds, drop)

    residual = [r[0] for r in rows if any(b in r[0] for b in BAD)]
    if residual:
        sys.exit("[阻断] 截面仍残留竞彩官方/北单/香港马会：%s" % "/".join(residual))
    if len(rows) < 12:
        sys.exit("[阻断] 实取仅 %d 家，<12 家硬闸，不得以少数家充均值" % len(rows))

    # ---- 一、逐家去水 ----
    dw = dewater(rows)
    print("## 一、取数（%d 家，每家一票）\n" % len(rows))
    print("| 机构 | 主 | 平 | 客 | 返还率 | 去水主 | 去水平 | 去水客 |")
    print("|---|---|---|---|---|---|---|---|")
    for (n, pv, r) in dw:
        x, y, z = [t for t in rows if t[0] == n][0][1:]
        print("| %s | %.2f | %.2f | %.2f | %.2f%% | %.2f | %.2f | %.2f |"
              % (n, x, y, z, r, pv[0], pv[1], pv[2]))
    print("\n剔除：%s；实取 %d 家" % ("、".join(dropped) if dropped else "无", len(rows)))

    rows14, _ = load(a.odds, [d for d in drop if d != "澳门"])
    ps = [[q[1][i] for q in dw] for i in range(3)]
    avg = [mean(ps[i]) for i in range(3)]
    avg = [v * 100 / sum(avg) for v in avg]
    if len(rows14) > len(rows):
        p14 = [mean([q[1][i] for q in dewater(rows14)]) for i in range(3)]
        p14 = [v * 100 / sum(p14) for v in p14]
        print("剔除澳门位移（相对 %d 家）：主 %+.2fpp｜平 %+.2fpp｜客 %+.2fpp"
              % (len(rows14), avg[0] - p14[0], avg[1] - p14[1], avg[2] - p14[2]))

    # ---- Δ 三道硬闸 ----
    d = [a.dmain, a.ddraw, a.daway]
    if abs(sum(d)) > 1e-9:
        sys.exit("[阻断] Δ 三端加总 %.2f ≠ 0" % sum(d))
    if max(abs(x) for x in d) > 2.5:
        sys.exit("[阻断] 单项 Δ %.2f > 2.5pp" % max(abs(x) for x in d))
    if sum(abs(x) for x in d) > 5.0:
        sys.exit("[阻断] Σ|Δ| %.2f > 5.0pp" % sum(abs(x) for x in d))

    p = [avg[i] + d[i] for i in range(3)]
    print("\n## 二、中枢\n")
    print("Δ：Δ主 %+.1f｜Δ平 %+.1f｜Δ客 %+.1f｜加总 %.2f｜单项最大 %.1f ≤ 2.5｜Σ|Δ| %.1f ≤ 5.0"
          % (d[0], d[1], d[2], sum(d), max(abs(x) for x in d), sum(abs(x) for x in d)))
    print("\n**p = %.2f / %.2f / %.2f**（Σ=%.2f）\n" % (p[0], p[1], p[2], sum(p)))
    for name, R in TRACKS:
        print("- %s 轨中枢 = %.4f ÷ p = **%.4f / %.4f / %.4f**"
              % (name, R, R / (p[0] / 100), R / (p[1] / 100), R / (p[2] / 100)))

    # ---- 三、宽度 ----
    sd = [std(ps[i], a.ddof) for i in range(3)]
    mult = [1.5, 1.0, 1.5]
    half, floored = [], []
    for i in range(3):
        raw = mult[i] * sd[i]
        half.append(max(raw, FLOOR))
        floored.append(raw < FLOOR)
    print("\n## 三、宽度（%d 家 std，pp 尺度）\n" % len(rows))
    print("| 端 | std | 倍数 | 原始半宽 | 采用半宽 | 下限 0.60pp |")
    print("|---|---|---|---|---|---|")
    for i, nm in enumerate(["主", "平", "客"]):
        print("| %s | %.3f pp | ×%.1f | %.3f pp | **%.3f pp** | %s |"
              % (nm, sd[i], mult[i], mult[i] * sd[i], half[i], "触发" if floored[i] else "未触发"))
    print("\n标准差口径：%s（n=%d）" % ("样本 ddof=1" if a.ddof == 1 else "总体 ddof=0", len(rows)))

    # ---- 四、三轨区间 ----
    print("\n## 四、三轨区间（p±h 反算）\n")
    print("| 赛果 | 93 区间 | 88.56 区间 | 87.78 区间 |")
    print("|---|---|---|---|")
    rng = {}
    for i, nm in enumerate(["主胜", "平局", "客胜"]):
        p_lo, p_hi = p[i] + half[i], p[i] - half[i]
        cells = []
        rng[i] = {}
        for name, R in TRACKS:
            lo = R / (p_lo / 100)
            hi = R / (p_hi / 100)
            rng[i][name] = (lo, hi)
            cells.append("%.2f ~ %.2f" % (lo, hi))
        print("| %s | **%s** | %s | %s |" % (nm, cells[0], cells[1], cells[2]))

    # ---- 五、返还率 ----
    avg_ret = mean([q[2] for q in dw])
    mkt = []
    for i in range(3):
        inv = sum(1 / r[1 + i] for r in rows)
        mkt.append(len(rows) / inv)
    imp = 100 / sum(1 / m for m in mkt)
    print("\n## 五、落地返还率（只报不锁）\n")
    print("- 截面 %d 家均返 **%.2f%%**" % (len(rows), avg_ret))
    print("- 截面隐含返还（按市场均价） **%.2f%%**" % imp)
    print("- 落地高于 93 轨 **%+.2fpp**、高于 87.78 轨 **%+.2fpp**；判定仍以 93 轨为准"
          % (imp - 93.0, imp - 87.78))

    # ---- 六、逐端判定 ----
    print("\n## 六、逐端判定（以 93 轨为准）\n")
    print("市场均价（%d 家等权调和）：**%.4f / %.4f / %.4f**\n" % (len(rows), mkt[0], mkt[1], mkt[2]))
    print("| 端 | 市场价 | 93 区间 | 位置 | 判定 |")
    print("|---|---|---|---|---|")
    for i, nm in enumerate(["主", "平", "客"]):
        lo, hi = rng[i]["93"]
        if mkt[i] > hi:
            pos, jd = "高于上沿 +%.2f%%" % ((mkt[i] / hi - 1) * 100), "有价（不接）"
        elif mkt[i] < lo:
            pos, jd = "低于下沿 %.2f%%" % ((mkt[i] / lo - 1) * 100), "有价（可接）"
        else:
            pos = "区间内，偏离中枢 %+.2f%%" % ((mkt[i] / (0.93 / (p[i] / 100)) - 1) * 100)
            jd = "无价"
        print("| %s | %.4f | %.2f ~ %.2f | %s | %s |" % (nm, mkt[i], lo, hi, pos, jd))

    if a.nost:
        print("\n## 附：怀旧版 H 曲线（仅当点名时启用）\n")
    print("\nλ = 2.70（仅标注，不参与定价）")


if __name__ == "__main__":
    main()