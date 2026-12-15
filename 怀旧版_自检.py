#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
怀旧版自检（常态表 · 87.78% 单轨版，2026-12-03 立）
用法：
  python3 怀旧版_自检.py --ratio 3.47 --rank 15 --adj 5.8
  python3 怀旧版_自检.py --p 60.9 22.6 16.5      # 直接给三端概率

基准：87.78% 为唯一定数，中枢 = 0.8778 / p，不设第二轨。
H 表：九月 09-05~09-29 剔除 B 段（09-18~22 放宽期）后 102 场实测中位，三端分表。
"""
import argparse, math

BASE = 0.8778

# 三端分表：(赔率下限, 赔率上限, 该箱半宽%) —— 常态表（102 场）
H_M = [(0, 1.40, 3.70), (1.40, 1.60, 3.42), (1.60, 1.90, 3.20), (1.90, 2.45, 2.97),
       (2.45, 3.20, 2.70), (3.20, 4.20, 2.80), (4.20, 4.90, 3.14), (4.90, 7.50, 3.50),
       (7.50, 99, 3.00)]
H_D = [(0, 1.40, 4.62), (1.40, 1.60, 3.57), (1.60, 1.90, 3.09), (1.90, 2.45, 3.02),
       (2.45, 3.20, 3.07), (3.20, 4.20, 2.94), (4.20, 4.90, 4.12), (4.90, 7.50, 4.00),
       (7.50, 99, 3.00)]
H_A = [(0, 1.40, 6.43), (1.40, 1.60, 4.56), (1.60, 1.90, 3.32), (1.90, 2.45, 3.12),
       (2.45, 3.20, 2.94), (3.20, 4.20, 3.21), (4.20, 4.90, 4.17), (4.90, 7.50, 4.59),
       (7.50, 99, 7.53)]
N_M = [(0, 1.40, 9), (1.40, 1.60, 20), (1.60, 1.90, 14), (1.90, 2.45, 21),
       (2.45, 3.20, 24), (3.20, 4.20, 5), (4.20, 4.90, 5), (4.90, 7.50, 5), (7.50, 99, 1)]
N_D = [(0, 1.40, 0), (1.40, 1.60, 0), (1.60, 1.90, 0), (1.90, 2.45, 0),
       (2.45, 3.20, 23), (3.20, 4.20, 65), (4.20, 4.90, 12), (4.90, 7.50, 4), (7.50, 99, 0)]
N_A = [(0, 1.40, 5), (1.40, 1.60, 3), (1.60, 1.90, 7), (1.90, 2.45, 20),
       (2.45, 3.20, 18), (3.20, 4.20, 17), (4.20, 4.90, 11), (4.90, 7.50, 17), (7.50, 99, 6)]


DUAL = {"主": 3.30, "平": 3.13, "客": 3.38}   # 09-05~09-14 双轨段 55 场实测中位（主任指定基准）


def _h(o, tab):
    for lo, hi, v in tab:
        if lo <= o < hi:
            return v
    return tab[-1][2]


def h_of(o, side, mode="dual"):
    if mode == "dual":
        return DUAL[side]
    return _h(o, {"主": H_M, "平": H_D, "客": H_A}[side])


def sample_of(o, side, mode="dual"):
    if mode == "dual":
        return 55
    for lo, hi, n in {"主": N_M, "平": N_D, "客": N_A}[side]:
        if lo <= o < hi:
            return n
    return 0


def band(p, side, mode="dual"):
    """中枢 = 0.8778 / p，区间 = 中枢 × (1 ± H%)"""
    o = BASE / (p / 100.0)
    h = h_of(o, side, mode)
    return o, o * (1 - h / 100.0), o * (1 + h / 100.0), h, sample_of(o, side, mode)



# FIFA 排名定档表（2026-06-14 主任亲自定，实例逐字留存于 会话记录台账.md）
# 档位: (最小差位, 最大差位, [(强队低,高),(平低,高),(弱队低,高)])
FIFA_BANDS = [
    ("A", 0, 3,   [(2.40, 2.60), (3.10, 3.35), (2.40, 2.60)]),
    ("B", 4, 8,   [(1.82, 1.92), (3.35, 3.55), (3.70, 4.00)]),
    ("C", 9, 15,  [(1.62, 1.72), (3.55, 3.75), (4.60, 5.30)]),
    ("D", 16, 30, [(1.38, 1.48), (4.10, 4.40), (6.50, 7.80)]),
    ("E", 31, 50, [(1.25, 1.32), (4.60, 5.00), (8.50, 10.50)]),
    ("F", 51, 9999,[(1.15, 1.22), (5.50, 6.20), (11.00, 15.00)]),
]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ratio", type=float)
    ap.add_argument("--rank", type=float, default=0)
    ap.add_argument("--adj", type=float, default=0.0)
    ap.add_argument("--fifa", nargs=2, type=int, metavar=("主队排名","客队排名"), help="国际赛专用：FIFA 排名差定档")
    ap.add_argument("--elo", type=float, help="跨级别专用：ClubElo 赛前期望得分率(%)，如 43.0")
    ap.add_argument("--p", nargs=3, type=float, help="【禁用】外部概率入口，只做拒绝拦截")
    ap.add_argument("--basic", help="【必填】基本面四模块：硬实力|伤病|状态|主客+交锋+战意，用 | 分隔")
    ap.add_argument("--adjitems", help="【必填】修正明细：名称:数值,名称:数值（合计须等于 --adj）")
    ap.add_argument("--band", choices=["dual","box"], default="dual",
                    help="半宽基准：dual=双轨段 3.30/3.13/3.38（默认，主任指定）；box=按赔率箱取中位")
    # ===== K 项（客胜产量闸，2026-12-08 主任批准）=====
    ap.add_argument("--gA", type=float, help="客队本季联赛客场场均进球")
    ap.add_argument("--hA", type=float, help="客队作客本场地历史场均进球（近6~12次）")
    ap.add_argument("--cH", type=float, help="主队本季主场场均失球")
    ap.add_argument("--gH", type=float, help="主队本季主场场均进球")
    ap.add_argument("--cA", type=float, help="客队本季联赛客场场均失球")
    ap.add_argument("--cHall", type=float, help="[退化替代] 主队本季整季场均失球（主场失球为 0 时用它顶 λA）")
    ap.add_argument("--cAall", type=float, help="[退化替代] 客队本季整季场均失球（客场失球为 0 时用它顶 λH）")
    ap.add_argument("--gHall", type=float, help="[退化替代] 主队本季整季场均进球（主场 0 场/0 球时用它顶 λH）")
    ap.add_argument("--gAall", type=float, help="[退化替代] 客队本季整季场均进球（客场 0 场/0 球时用它顶 λA）")
    a = ap.parse_args()

    # ===== 基本面硬闸（2026-12-03 主任要求：漏基本面即废单）=====
    import sys
    ok_basic = True
    if not a.basic:
        print("✗ 拒绝出单：缺 --basic（硬实力|伤病|状态|主客+交锋+战意 四模块，'|' 分隔）")
        print("  只给公式区间不给基本面 = 废单，不计入统计。")
        ok_basic = False
    else:
        seg = [s.strip() for s in a.basic.split("|")]
        if len(seg) != 4:
            print(f"✗ 拒绝出单：--basic 必须四段，当前 {len(seg)} 段")
            ok_basic = False
        else:
            banned = ("待查", "暂无", "不详", "略", "无", "n/a", "同上", "待定")
            for i, sg in enumerate(seg):
                if len(sg) < 8:
                    print(f"✗ 拒绝出单：第 {i+1} 模块只有 {len(sg)} 字，必须写硬数据与解读")
                    ok_basic = False
                if sg in banned:
                    print(f"✗ 拒绝出单：第 {i+1} 模块是占位词「{sg}」")
                    ok_basic = False

    if not a.adjitems:
        print("✗ 拒绝出单：缺 --adjitems（修正明细，如 伤病:-1.0,状态:-1.5,交锋:-1.0,战意:-1.0）")
        ok_basic = False
    else:
        tot = 0.0
        for it in a.adjitems.split(","):
            it = it.strip()
            if not it:
                continue
            if ":" not in it:
                print(f"✗ 拒绝出单：修正项「{it}」缺数值，格式 名称:数值")
                ok_basic = False
                continue
            nm, v = it.rsplit(":", 1)
            try:
                tot += float(v)
            except ValueError:
                print(f"✗ 拒绝出单：修正项「{it}」数值非法")
                ok_basic = False
        if abs(tot - a.adj) > 0.051:
            print(f"✗ 拒绝出单：修正项合计 {tot:+.1f} ≠ --adj {a.adj:+.1f}，对不上")
            ok_basic = False

    if not ok_basic:
        sys.exit(2)

    if a.p:
        import sys
        print("✗ 拒绝执行：--p 是外部概率入口（机构均值/去水/手填），怀旧版 p 只认公式。")
        print("  正确用法：--ratio <主/客身价比> --rank <客队排名-主队排名> [--adj <基本面修正pp>]")
        print("  要用机构均值请走 V2.6.1，两端不得混用。")
        sys.exit(2)

    if a.fifa is not None:
        import sys
        rh, ra = a.fifa
        d = abs(rh - ra)
        hitb = None
        for nm, lo, hi, od in FIFA_BANDS:
            if lo <= d <= hi:
                hitb = (nm, od); break
        if hitb is None:
            print("✗ 排名差超出定档表"); sys.exit(3)
        nm, od = hitb
        strong = sum(od[0]) / 2.0
        draw   = sum(od[1]) / 2.0
        weak   = sum(od[2]) / 2.0
        S = 1/strong + 1/draw + 1/weak
        p_strong = (1/strong)/S*100.0
        p_draw   = (1/draw)/S*100.0
        p_weak   = (1/weak)/S*100.0
        if rh < ra:      # 主队排名更靠前 → 主队是强队
            pm, pp, pk = p_strong, p_draw, p_weak
        else:
            pm, pp, pk = p_weak, p_draw, p_strong
        src = f"国际赛·FIFA 定档 {nm} 档（差 {d} 位）"
    elif a.elo is not None:
        # 跨级别分支：只认 ClubElo 官方给的赛前期望得分率 E
        # E = p主 + 0.5*p平 ; p平 = 12.834 + 0.830*p主 - 0.011*p主^2
        import sys
        E = a.elo / 100.0
        A, B, C = 0.011, 0.830, 12.834
        # x + 0.5*(C + B*x - A*x^2) = E*100
        qa = -0.5 * A            # 0.0055
        qb = 1.0 + 0.5 * B       # 1.415
        qc = 0.5 * C - a.elo     # 6.417 - E
        disc = qb*qb - 4*qa*qc
        if disc < 0:
            print("✗ Elo 分值超出可解区间"); sys.exit(3)
        root = (-qb + disc**0.5) / (2*qa)   # 取正根（<100）
        if not (0 < root < 100):
            root = (-qb - disc**0.5) / (2*qa)
        if not (0 < root < 100):
            print("✗ 反解失败：根不在 (0,100)"); sys.exit(3)
        pm = root
        pp = C + B*pm - A*pm*pm
        pk = 100.0 - pm - pp
        src = "跨级别·Elo 反解（非纯独立） E=%.1f%%" % a.elo
    else:
        if a.ratio is None:
            import sys
            print("✗ 拒绝执行：缺 --ratio（主队身价 ÷ 客队身价），无法生成独立公允 p。")
            sys.exit(2)
        # 2026-12-12 主任令：名次项改为「分区斜率 + 10 位封顶」
        # |rank| ≤ 10 段：0.60 pp/位；|rank| > 10 段：斜率归 0（只计 10 位）
        # 依据：九月 27 场可回归样本扫描，cap10 + k=0.60 残差 4.10pp（旧 0.431 为 4.17、0.800 为 4.93）
        pm = 6.836 * math.log(a.ratio) + 0.60 * max(-10.0, min(10.0, a.rank)) + 40.12 + a.adj
        pp = 12.834 + 0.830 * pm - 0.011 * pm * pm
        pk = 100 - pm - pp
        src = "公式（身价比+排名差，独立公允）"
    # ===== K 项：客胜产量闸（2026-12-08 主任批准，仅同联赛通道启用）=====
    # 2026-12-08 修：参数用 is not None 判定（0.00 是合法战况，不是"没填"）；
    #                 λ 出现 0 不再整段静默跳过，按整季场均替代并显式打印退化路径。
    kline = None
    k_on = False
    pkK = None          # 泊松客胜（产量闸目标值），供 D 项做连续门控
    pk_pre = None       # K 项之前的客胜残差
    pm_pre = pm          # D 项判据：抛物线原始 p主（K 项之前）
    if a.fifa is not None or a.elo is not None:
        kline = "K 项不适用：国家队 / 跨联赛通道不做产量闸"
    elif a.gA is None or a.cH is None or a.gH is None or a.cA is None:
        kline = "K 项未启用：同联赛通道但产量参数不全（需 --gH/--cA/--gA/--cH 四项）"
    else:
        hA = a.hA if a.hA else a.gA          # 无对赛样本时退化为整季客场场均进球
        hsrc = "对赛样本" if a.hA else "无对赛样本→按整季客场"
        deg = []
        cH_u, cA_u, gH_u, gA_u = a.cH, a.cA, a.gH, a.gA
        if gH_u <= 0:                        # 主队零主场样本：λH 会被 0 拖死（不止除零，会直接归零）
            if a.gHall and a.gHall > 0:
                gH_u = a.gHall
                deg.append(f"主场进球 0.00 → 按整季 {gH_u:.2f} 替代")
            else:
                deg.append("主队主场进球 0.00（无主场样本）且未给整季值（--gHall）")
        if gA_u <= 0:
            if a.gAall and a.gAall > 0:
                gA_u = a.gAall
                deg.append(f"客场进球 0.00 → 按整季 {gA_u:.2f} 替代")
            else:
                deg.append("客队客场进球 0.00（无客场样本）且未给整季值（--gAall）")
        if cH_u == 0:                        # 主队主场零失球：λA 会被 0 拖死
            if a.cHall and a.cHall > 0:
                cH_u = a.cHall
                deg.append(f"主场失球 0.00 → 按整季 {cH_u:.2f} 替代")
            else:
                deg.append("主场失球 0.00 且未给整季值（--cHall）")
        if cA_u == 0:                        # 客队客场零失球：λH 会被 0 拖死
            if a.cAall and a.cAall > 0:
                cA_u = a.cAall
                deg.append(f"客场失球 0.00 → 按整季 {cA_u:.2f} 替代")
            else:
                deg.append("客场失球 0.00 且未给整季值（--cAall）")
        if cH_u <= 0 or cA_u <= 0 or gH_u <= 0 or gA_u <= 0:
            kline = "K 项退化停用：" + "；".join(deg) + "，λ 无法闭合，本场不做产量闸"
        else:
            if not a.hA:
                hA = gA_u                    # 退化后 hA 跟整季客场进球走
            lamH = math.sqrt(gH_u * cA_u)             # 主队主场产量 × 客队客场失球，几何均值
            lamA = math.sqrt(min(gA_u, hA) * cH_u)     # 有对赛样本取更保守的一侧
            ratio = lamA / lamH
            head = ("K 项退化（" + "；".join(deg) + f"）：" if deg else "")
            if ratio < 0.60:                            # 明显产量劣势才启用，常规场次不介入
                pk_pre = pk
                def _pois(lam, k):
                    return math.exp(-lam) * lam ** k / math.factorial(k)
                NM = 11
                pH = [_pois(lamH, i) for i in range(NM)]
                pA = [_pois(lamA, i) for i in range(NM)]
                p_away = sum(pH[i] * pA[j] for i in range(NM) for j in range(i + 1, NM))
                pk_K = p_away * 100.0
                pkK = pk_K
                if pk_K < pk:
                    gap = pk - pk_K
                    w_m = pm / (pm + pp)
                    w_p = pp / (pm + pp)
                    pm += gap * w_m
                    pp += gap * w_p
                    pk = pk_K
                    k_on = True
                    kline = f"{head}K 项启用（{hsrc}）：λH={lamH:.2f} λA={lamA:.2f}（λA/λH={ratio:.2f}<0.60），客胜 {pk_K+gap:.1f}% → {pk_K:.1f}%，缺口 {gap:.1f}pp 按主平原比例回填"
                else:
                    kline = f"{head}K 项判定（{hsrc}）：λH={lamH:.2f} λA={lamA:.2f}（λA/λH={ratio:.2f}<0.60），泊松客胜 {pk_K:.1f}% ≥ 残差 {pk:.1f}%，不启用"
            else:
                kline = f"{head}K 项未触发：λH={lamH:.2f} λA={lamA:.2f}（λA/λH={ratio:.2f} ≥ 0.60，产量劣势不够深）"

    # ===== D 项：平局中段折价（2026-12-08 主任定 D=9.0pp，判据 p主 50~68）=====
    dline = None
    D_OFF = 9.0
    W_REF = 5.0          # 产量闸缺口 5pp 起按满额计，向下线性衰减，避免 K 开关处 D 项断层
    if pkK is not None and 50.0 <= pm_pre < 68.0:
        w_k = min(max(pk_pre - pkK, 0.0) / W_REF, 1.0)
        if pm_pre < 53.0:
            ramp = (pm_pre - 50.0) / 3.0
        elif pm_pre <= 59.0:
            ramp = 1.0
        else:
            ramp = (68.0 - pm_pre) / 9.0
        D_nom = D_OFF * ramp * w_k
        take = min(D_nom, max(pp - pk, 0.0))   # 结构闸：折后 p平 不得低于 p客
        pp -= take
        pm += take
        if take < D_nom - 0.01:
            dline = f"D 项结构闸：p平 只允许折到与 p客 齐平，实折 {take:.2f}pp（名义 {D_nom:.2f}pp），差额 {D_nom-take:.2f}pp 未落"
        elif D_nom < D_OFF - 0.01:
            dline = f"D 项过渡带：p主 {pm_pre:.1f}% 落在带边，折价 {D_nom:.2f}pp（满额 {D_OFF:.1f}pp）"
        else:
            dline = f"D 项启用：原始 p主 {pm_pre:.1f}%（满额系数 {ramp:.2f}），产量闸缺口权重 {w_k:.2f}，平局 −{take:.2f}pp 转给主胜"
    else:
        if pkK is None:
            dline = f"D 项未触发：K 项未启用（无产量闸目标），p主 {pm_pre:.1f}% 即使落在 50~68 段也不折"
        else:
            dline = f"D 项未触发：p主 {pm_pre:.1f}% 不在 50~68 段"

    s = pm + pp + pk

    warn = []
    print("=" * 60)
    for i, sg in enumerate([x.strip() for x in a.basic.split("|")]):
        print(f"基本面{i+1}：{sg}")
    print(f"修正明细：{a.adjitems} ｜ 合计 {a.adj:+.1f}pp")
    print("-" * 60)
    print(f"怀旧版自检 ｜ {src} ｜ 常态表 ｜ 基准 87.78%")
    print("-" * 60)
    print(f"p：主 {pm:.1f}%  平 {pp:.1f}%  客 {pk:.1f}%   Σ={s:.1f}%")
    if kline:
        print(kline)
    if dline:
        print(dline)
    print("-" * 60)
    print(f"{'端口':<6}{'87.78% 区间':<18}{'半宽%':<8}{'样本':<6}")
    for name, p, side in (("主胜", pm, "主"), ("平局", pp, "平"), ("客胜", pk, "客")):
        o, lo, hi, dp, n = band(p, side, a.band)
        print(f"{name:<6}{lo:.2f} ~ {hi:.2f}".ljust(20) + f"{dp:<8.2f}{n:<6}")
        if n < 6:
            warn.append(f"{name} 端 H={dp:.2f}% 取自 {n} 个端点的薄档")
    print("-" * 60)
    print("λ = 2.70（基准线，不参与定价）")
    ok = True
    if abs(s - 100) > 0.5:
        print(f"✗ 校验失败：三端 Σ={s:.1f}，偏离 100 超过 0.5")
        ok = False
    if min(pm, pp, pk) <= 0:
        print("✗ 校验失败：出现非正概率")
        ok = False
    if ok:
        print("✓ 三端 Σ 闭合")
    print("✓ 统一基准 87.78%（唯一定数，不设第二轨）")
    for w in warn:
        print("△ " + w)
    print("=" * 60)


if __name__ == "__main__":
    main()
