#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
双版本隔离检查（机械拦截，不靠记性）
用法:
    python3 双版本隔离检查.py <文件> --ver B
    python3 双版本隔离检查.py <文件> --ver A
命中对方版本专属词 -> 打印行号并 exit 1（不许出稿）
"""
import sys, re

# A 版（2.61）专属：B 版出现即判串版
A_ONLY = [
    "扣水钱", "名义越界", "净价", "小价可接", "大价可接",
    "落地返还率", "Σp", "归一", "泊松",
    # λ 不列入：λ = 2.70 为两版共用的标注项（用户口径），非 A 版专属
    "三步定价", "偏差表", "突兀核查", "竞彩落位",
    "Δ≤2.5", "三端Δ", "三端 Δ",
    "只报不锁",
]

# B 版（九月原文）专属：A 版出现即判串版
B_ONLY = [
    "88.56", "0.9523", "市场盘面验证", "海外初盘",
    "九段", "一句格局", "硬实力与伤病", "状态与主客场",
    "历史交锋", "战术与战意",
]

def scan(path, ver):
    bad = A_ONLY if ver == "B" else B_ONLY
    other = "A(2.61)" if ver == "B" else "B(九月原文)"
    hits = []
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            for w in bad:
                if w in line:
                    hits.append((i, w, line.strip()[:90]))
    if not hits:
        print(f"[通过] {path} 判为 {ver} 版，未命中 {other} 专属词")
        return 0
    print(f"[拦截] {path} 判为 {ver} 版，命中 {other} 专属词 {len(hits)} 处：")
    for i, w, t in hits:
        print(f"  行{i:>5}  「{w}」  {t}")
    print("\n结论：串版，禁止出稿。")
    return 1

if __name__ == "__main__":
    if len(sys.argv) < 4 or sys.argv[2] != "--ver":
        print(__doc__); sys.exit(2)
    sys.exit(scan(sys.argv[1], sys.argv[3].upper()))