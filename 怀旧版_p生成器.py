#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
怀旧版 p 生成器 · 冻结版 v1.0（2026-12-01）
=========================================
口径文件：公允区间开盘口径_怀旧版93-8778.md
公式冻结，任何改动必须改版本号并记入 怀旧版_变更日志.md。

用法：
    python3 怀旧版_p生成器.py --ratio 3.47 --rank 15 --adj 7.4
    python3 怀旧版_p生成器.py --ratio 0.111 --rank -13

参数：
    --ratio  主队身价 / 客队身价（正数）
    --rank   客队排名 - 主队排名（正数=主队排名更靠前）
    --adj    修正量 pp（可正可负，-8 ~ +8；不填=0）
    --width  p 带半宽，默认 3.0
"""
import argparse, math

R1 = 0.9300          # 第一轨名义返还率
R2 = 0.8778          # 第二轨
K  = R2 / R1         # 0.943871
LAMBDA = 2.70        # 基准线，不参与定价

RANK_K   = 0.60   # 名次项斜率 pp/位（2026-12-12 主任令：分区斜率）
RANK_CAP = 10.0   # 名次差封顶位数；|rank|>10 段斜率归 0

def rank_term(rank):
    return RANK_K * max(-RANK_CAP, min(RANK_CAP, rank))

def make_p(ratio, rank, adj=0.0):
    pm = 6.836 * math.log(ratio) + rank_term(rank) + 40.12 + adj
    pp = 12.834 + 0.830 * pm - 0.011 * pm * pm
    pk = 100.0 - pm - pp
    return pm, pp, pk

H_PTS = [(1.40, 3.50), (1.60, 3.60), (1.90, 4.20), (2.15, 4.45), (2.45, 4.50),
         (2.80, 4.65), (3.20, 5.00), (3.65, 5.00), (4.20, 6.00), (4.90, 6.35),
         (6.00, 7.30), (99.0, 7.30)]

def h_of(o):
    if o <= 1.40:
        return 3.50
    for i in range(len(H_PTS) - 1):
        x0, y0 = H_PTS[i]; x1, y1 = H_PTS[i + 1]
        if x0 <= o < x1:
            return y0 + (y1 - y0) * (o - x0) / (x1 - x0)
    return 7.30

def band(p, w=None):
    o = R1 / (p / 100.0)
    h = h_of(o)
    return (o * (1 - h / 100.0), o * (1 + h / 100.0))

ADJ_RULES = [
    ("主胜上调 +4~+8", "主场跨季连胜/零封 + 客队客场连败或垫底 + 交锋长期压制"),
    ("主胜下调 -4~-8", "主队攻防轴核心同时伤停（门将/中锋/中卫） + 客队连胜领跑"),
    ("平局上调 +2~+4", "双方近期平局率高 + 交锋平局占比>40% + 杯赛轮换"),
    ("客胜上调 +3~+7", "客队身价高一级且近5场全胜 + 主队主场刚被逆转"),
]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ratio", type=float, required=True)
    ap.add_argument("--rank", type=float, default=0.0)
    ap.add_argument("--adj", type=float, default=0.0)
    ap.add_argument("--width", type=float, default=3.0)
    a = ap.parse_args()

    pm, pp, pk = make_p(a.ratio, a.rank, a.adj)
    print("=" * 62)
    print("输入：身价比 %.3f（ln=%.3f）｜排名差 %+.0f｜修正 %+.1fpp" % (a.ratio, math.log(a.ratio), a.rank, a.adj))
    print("中枢 p：主 %.1f%%  平 %.1f%%  客 %.1f%%   Σ=%.1f%%" % (pm, pp, pk, pm + pp + pk))
    print("-" * 62)
    print("%-6s %-18s %-18s" % ("端口", "93.00%% 轨", "87.78%% 轨"))
    for name, p in (("主胜", pm), ("平局", pp), ("客胜", pk)):
        lo93, hi93 = band(p)
        lo87, hi87 = lo93 * K, hi93 * K
        print("%-6s %8.2f ~ %-7.2f %8.2f ~ %-7.2f" % (name, lo93, hi93, lo87, hi87))
    print("-" * 62)
    print("λ = %.2f（基准线，不参与定价）" % LAMBDA)
    print("带宽：按 H 曲线（相对中枢）取，不设 pp 带宽")
    if a.adj:
        print("修正 %+.1fpp —— 正文必须写三条硬数据支撑" % a.adj)
    else:
        print("修正 0 —— 若做偏移，须匹配下列条款之一并写三条硬数据：")
        for k, v in ADJ_RULES:
            print("   %-16s %s" % (k, v))
    print("=" * 62)

if __name__ == "__main__":
    main()
