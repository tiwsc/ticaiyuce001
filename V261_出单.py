#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""V2.6.1 / 怀旧版 出单器：强制六块结构，缺块即报错。
用法：
  python3 V261_出单.py --match "勒沃库森 VS 莱比锡" --odds odds.csv \
      --drop 竞彩官方,北单SP,香港马会 --dmain -1.0 --ddraw 0 --daway 1.0 \
      --p-nost 43.2,28.2,28.6
odds.csv 每行：机构,主,平,客（可只写一次，脚本自动合并三元组全等者）
"""
import sys, csv, argparse

E = [(1.20,4.13),(1.40,4.13),(1.60,3.75),(1.90,3.42),(2.10,3.35),(2.40,3.25),
     (2.70,3.20),(3.30,3.20),(3.60,3.32),(4.20,4.02),(5.20,5.22),(6.50,6.00),(7.50,6.00)]
H = [(1.40,3.50),(1.60,3.60),(1.90,4.20),(2.15,4.45),(2.45,4.50),(2.80,4.65),
     (3.20,5.00),(3.65,5.00),(4.20,6.00),(4.90,6.35),(6.00,7.30)]
K = 0.8778 / 0.9300

def interp(tab, o, floor=None):
    if o <= tab[0][0]:
        return tab[0][1]
    for i in range(len(tab)-1):
        x0,y0 = tab[i]; x1,y1 = tab[i+1]
        if x0 <= o < x1:
            return y0 + (y1-y0)*(o-x0)/(x1-x0)
    return tab[-1][1]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--match", required=True)
    ap.add_argument("--odds", required=True)
    ap.add_argument("--drop", default="")
    ap.add_argument("--dmain", type=float, default=0.0)
    ap.add_argument("--ddraw", type=float, default=0.0)
    ap.add_argument("--daway", type=float, default=0.0)
    ap.add_argument("--p-nost", default="")
    # ===== 2.61 第一步取数条款（2026-12-08 用户裁定，硬性）=====
    ap.add_argument("--tb-date", required=True, help="竞彩日 YYYY-MM-DD")
    ap.add_argument("--tb-time", required=True, help="取数截面时刻 YYYY-MM-DD HH:MM:SS")
    ap.add_argument("--tb-src", required=True, help="来源，如 500截面/24家接口")
    a = ap.parse_args()

    # 硬闸：Δ 三条约束
    s = a.dmain + a.ddraw + a.daway
    mx = max(abs(a.dmain), abs(a.ddraw), abs(a.daway))
    tot = abs(a.dmain) + abs(a.ddraw) + abs(a.daway)
    assert abs(s) < 1e-9, "Δ 加总不为 0 → 阻断"
    assert mx <= 2.5, "单项 Δ > 2.5pp → 阻断"
    assert tot <= 5.0, "Σ|Δ| > 5.0 → 阻断"

    rows, dropped = [], []
    for line in open(a.odds, encoding="utf-8-sig"):
        parts = [x.strip() for x in line.strip().split(",") if x.strip()]
        if len(parts) != 4:
            continue
        n, x, y, z = parts[0], float(parts[1]), float(parts[2]), float(parts[3])
        if n in [d.strip() for d in a.drop.split(",") if d.strip()]:
            dropped.append((n, 1/x))
            continue
        rows.append((n, x, y, z))

    # 合并三元组全等
    merged, seen = [], {}
    for n, x, y, z in rows:
        key = (x, y, z)
        if key in seen:
            merged[seen[key]][0] = merged[seen[key]][0] + "/" + n
        else:
            seen[key] = len(merged)
            merged.append([n, x, y, z])

    # ===== 取数条款硬闸（2026-12-08 裁定）=====
    BAD = ("竞彩官方", "北单", "香港马会")
    left = [m[0] for m in merged if m[0].strip() == "1" or any(b in m[0] for b in BAD)]
    assert not left, "取数截面中仍残留竞彩官方/北单/香港马会（%s）→ 阻断，不得以次充好" % "/".join(left)
    assert len(rows) >= 12, "提交仅 %d 行（<12 家硬闸）→ 阻断，不允许以少数家充多家均值" % len(rows)
    if len(merged) < 12:
        print("\n⚠ 同源合并后 %d 组（提交 %d 行）：同价同集团按 1 票计，已在台账注明" % (len(merged), len(rows)))
    if len(rows) < 14:
        print("\n⚠ 固定样本应为 500 页面前 15 家剔三家 = 14 家，本单仅 %d 家，台账须注明缺哪家" % len(rows))

    ps = []
    print("## 第2块 · 逐家表（%d 家）\n" % len(merged))
    print("| 机构 | 内含返还率 | 主 | 平 | 客 |")
    print("|---|---|---|---|---|")
    for n, x, y, z in merged:
        inv = 1/x + 1/y + 1/z
        p = [100/x/inv, 100/y/inv, 100/z/inv]
        ps.append(p)
        print("| %s | %.2f%% | %.2f | %.2f | %.2f |" % (n, 100/inv, p[0], p[1], p[2]))

    avg = [sum(r[i] for r in ps)/len(ps) for i in range(3)]
    avg = [v*100/sum(avg) for v in avg]
    print("\n剔除：%s" % ("、".join(n for n,_ in dropped) if dropped else "无"))
    print("等权均值 **%.2f / %.2f / %.2f**（Σ=%.2f）" % (avg[0], avg[1], avg[2], sum(avg)))

    p = [avg[0]+a.dmain, avg[1]+a.ddraw, avg[2]+a.daway]
    print("\n## 第3块 · Δ 计算行\n")
    print("Δ 计算：Δ主 %+.1f｜Δ平 %+.1f（证据：____必填，无则写“无”）｜Δ客 %+.1f"
          "｜加总 %.2f｜单项最大 %.1f ≤ 2.5｜合计 %.1f ≤ 5.0"
          % (a.dmain, a.ddraw, a.daway, s, mx, tot))
    print("\n## 第4块 · Δ 依据\n— 主：____（缺则写“无”）\n— 平：____（三类证据缺一即为 0）\n— 客：____")
    print("\n## 第5块 · 四模块基本面\n— 硬实力：\n— 伤病与状态：\n— 主客场：\n— 交锋与战术战意：")

    print("\n## 第6块 · 双轨区间\n")
    print("| 版本 | 轨道 | 主胜 | 平局 | 客胜 |")
    print("|---|---|---|---|---|")
    o93 = [0.93/(v/100) for v in p]
    o88 = [v*K for v in o93]
    e93 = [interp(E, v) for v in o93]
    print("| V2.6.1 | 93.00%% | %.2f ~ %.2f | %.2f ~ %.2f | %.2f ~ %.2f |"
          % (o93[0]*(1-e93[0]/100), o93[0]*(1+e93[0]/100),
             o93[1]*(1-e93[1]/100), o93[1]*(1+e93[1]/100),
             o93[2]*(1-e93[2]/100), o93[2]*(1+e93[2]/100)))
    print("| V2.6.1 | 87.78%% | %.2f ~ %.2f | %.2f ~ %.2f | %.2f ~ %.2f |"
          % (o88[0]*(1-e93[0]/100), o88[0]*(1+e93[0]/100),
             o88[1]*(1-e93[1]/100), o88[1]*(1+e93[1]/100),
             o88[2]*(1-e93[2]/100), o88[2]*(1+e93[2]/100)))
    if a.p_nost:
        q = [float(x) for x in a.p_nost.split(",")]
        print("\n怀旧版 p %.1f / %.1f / %.1f（Σ=%.1f）" % (q[0], q[1], q[2], sum(q)))
        n93 = [0.93/(v/100) for v in q]
        n88 = [v*K for v in n93]
        h93 = [interp(H, v) for v in n93]
        print("| 怀旧版 | 93.00%% | %.2f ~ %.2f | %.2f ~ %.2f | %.2f ~ %.2f |"
              % (n93[0]*(1-h93[0]/100), n93[0]*(1+h93[0]/100),
                 n93[1]*(1-h93[1]/100), n93[1]*(1+h93[1]/100),
                 n93[2]*(1-h93[2]/100), n93[2]*(1+h93[2]/100)))
        print("| 怀旧版 | 87.78%% | %.2f ~ %.2f | %.2f ~ %.2f | %.2f ~ %.2f |"
              % (n88[0]*(1-h93[0]/100), n88[0]*(1+h93[0]/100),
                 n88[1]*(1-h93[1]/100), n88[1]*(1+h93[1]/100),
                 n88[2]*(1-h93[2]/100), n88[2]*(1+h93[2]/100)))

    print("\n中枢 V2.6.1 %.4f / %.4f / %.4f ｜ 实返 %.3f%% / %.3f%%"
          % (o93[0], o93[1], o93[2], 100/sum(1/v for v in o93), 100/sum(1/v for v in o88)))
    print("λ = 2.70（仅标注，不参与定价）")

    # ===== 取数台账落盘（来源可追）=====
    import os
    tb = "2.61取数台账.csv"
    newfile = not os.path.exists(tb)
    with open(tb, "a", encoding="utf-8-sig") as f:
        if newfile:
            f.write("竞彩日,场次,取数时刻,来源,家数,剔除项,均值主,均值平,均值客,"
                    "93返还率,V261中枢主,V261中枢平,V261中枢客,赛果,比分,赛源\n")
        f.write("%s,%s,%s,%s,%d,%s,%.4f,%.4f,%.4f,%.2f,%.4f,%.4f,%.4f,待填,待填,待填\n" % (
            a.tb_date, a.match, a.tb_time, a.tb_src, len(merged),
            "、".join(n for n, _ in dropped) or "无",
            avg[0], avg[1], avg[2], 100/sum(1/v for v in o93),
            o93[0], o93[1], o93[2]))
    print("\n台账已写入 2.61取数台账.csv（%s %s｜%d 家｜%s）"
          % (a.tb_date, a.tb_time, len(merged), a.tb_src))

if __name__ == "__main__":
    main()
