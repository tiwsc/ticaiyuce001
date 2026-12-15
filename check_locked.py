#!/usr/bin/env python3
# 六节严格校验｜基准＝trajectory 第 17163 条「云达不莱梅 2-2 帕德博恩」原稿（fid 1428563）
import sys, re

WIDE = '| 端口 | 93 轨 | 93 区间 | 93 半宽 | 87.78 轨 | 87.78 区间 | 87.78 半宽 | 88.78 轨 | 88.78 区间 | 88.78 半宽 |'

def wide_rows(sec):
    rows = []
    for l in sec.split('\n'):
        m = re.match(r'\| (主胜|平局|客胜) \|', l)
        if m:
            rows.append(m.group(1))
    return rows

def wide_ok(sec):
    for l in sec.split('\n'):
        if re.match(r'\| (主胜|平局|客胜) \|', l):
            cells = [c.strip().replace("*","") for c in l.strip().strip("|").split("|")]
            if len(cells) != 10:
                return False
            for i in range(3):
                if not re.fullmatch(r'\d+\.\d{4}', cells[1+3*i]):
                    return False
                if not re.fullmatch(r'\d+\.\d{2}~\d+\.\d{2}', cells[2+3*i]):
                    return False
                if not re.fullmatch(r'\d+\.\d{2}%', cells[3+3*i]):
                    return False
    return True

def secs(t):
    parts = re.split(r'^## ', t, flags=re.M)
    d = {}
    for p in parts[1:]:
        name = p.split('\n', 1)[0].strip()
        d[name] = p
    def get(prefix):
        for k, v in d.items():
            if k.startswith(prefix):
                return v
        raise KeyError(prefix)
    return d, get

def main(path):
    t = open(path, encoding='utf-8').read()
    raw, s = secs(t)
    ok, bad = [], []
    def chk(c, label):
        (ok if c else bad).append(label)
    chk(not t.lstrip().startswith('# '), '首行不是 H1（基准稿为粗体行）')
    chk(re.search(r'^\*\*.+?第 .+? 轮｜\d\d-\d\d \d\d:\d\d（北京时间）｜.+? \d+-\d+ .+?（半场 \d+-\d+）\*\*', t, flags=re.M), '首行含 轮次｜时间（北京时间）｜比分（半场）')
    need = ['一、取数截面', '二、2.61V 三轨表', '三、怀旧版', '四、初盘', '五、基本面四模块', '六、复盘判定']
    chk(all(any(k.startswith(x) for k in raw) for x in need), '六个二级节名齐全')
    one = s('一、取数截面')
    keys = ['截面时点', '距开球', '家数', '剔除项', '均返', '去水三端', '价位陈旧项', '最低/最高返回率']
    head = [l for l in one.split('\n') if l.startswith('| 截面时点')]
    chk(len(head) == 1, '一节为单行横表（8 列一行，不竖排）')
    chk(head and [c.strip() for c in head[0].strip().strip('|').split('|')] == keys, '一节 8 列齐备且按键序')
    body = [l for l in one.split('\n') if l.startswith('| 2026-')]
    chk(body and len([c for c in body[0].split('|') if c.strip()]) == 8, '一节值行 8 格填满')
    chk('剔澳门复核' not in one, '一节不含“剔澳门复核”行（该项进红字备案②）')
    two = s('二、2.61V 三轨表')
    chk('λ = 2.70' in two, 'λ=2.70 已标')
    chk(WIDE in two, '二节 10 列宽表（端口/三轨×轨·区间·半宽）')
    chk(wide_rows(two) == ['主胜', '平局', '客胜'], f'二节 3 行＝主胜/平局/客胜（实为 {wide_rows(two)}）')
    chk(wide_ok(two), '二节 9 格齐备：轨 4 位小数、区间两位、半宽带%')
    chk('<span style="color:#d00000">' in two and '取数风险备案' in two, '二节红字备案在位')
    chk(all(k in two for k in ['①', '②', '③', '④', '⑤', '⑥']), '备案 ①~⑥ 齐备')
    chk('剔掉后' in two, '备案②含剔澳门后的三端与主端变化')
    three = s('三、怀旧版')
    for k in ['身价：', '比价', 'ln', '身价项', '赛前排名', '名次差', '名次项', '- p主 = 40.12', 'p平 =', 'p客 =', 'pk−pp', '偏差对市场']:
        chk(k in three, f'三节含「{k}」')
    chk(WIDE in three, '三节 10 列宽表（同二节版式）')
    chk(wide_rows(three) == ['主胜', '平局', '客胜'], f'三节 3 行＝主胜/平局/客胜（实为 {wide_rows(three)}）')
    chk(wide_ok(three), '三节 9 格齐备：轨 4 位小数、区间两位、半宽带%')
    chk('| 1.9481 | 1.88~2.01 | 3.30%' in three or '3.30%' in three, '三节 87.78 用固定半宽 3.30/3.13/3.38')
    four = s('四、初盘')
    chk('| 机构 | 初盘 | 12:00 截面 | 终盘 | 主端走向 |' in four, '四节 5 列机构表')
    n = len(re.findall(r'^\| (?!机构)[^\|]+ \| .*（.*） \| .* \| \*\*.*\*\* \|', four, flags=re.M))
    chk(n >= 6, f'四节机构 ≥6 家（实为 {n}）')
    bl = [re.sub(r'[：:].*', '', l[2:]).replace('**', '').strip() for l in four.split('\n') if l.startswith('- ')]
    chk(bl == ['断面', '单向大额', '路径'], f'四节仅 3 条（断面/单向大额/路径），实为 {bl}')
    five = s('五、基本面四模块')
    for k in ['**1）硬实力与阵容**', '**2）状态与主客场**', '**3）历史交锋**', '**4）战术与战意**']:
        chk(k in five, f'五节 {k}')
    m2 = five.split('**2）状态与主客场**')[1].split('**3）历史交锋**')[0]
    chk('进' in m2 and '失' in m2 and '主场' in m2 and '客场' in m2, '五节 2) 含进失球 + 主客场分段')
    m3 = five.split('**3）历史交锋**')[1].split('**4）战术与战意**')[0]
    chk('进' in m3 and '失' in m3 and '大球' in m3 and '小球' in m3 and '样本' in m3, '五节 3) 含进失球/大小球/样本量')
    chk(not re.search(r'^\|', m2, flags=re.M) and not re.search(r'^\|', m3, flags=re.M), '五节 2)/3) 不用表格摘要替代')
    chk(('盘口' in five or '亚盘' in five), '五节 4) 含盘口与概率错配判断')
    six = s('六、复盘判定')
    order = ['2.61 覆盖', '2.61 判向', '怀旧判定', 'pk>pp 闸门', '澳门动向', '单向大额', '断面', '让球', '技术统计', '进球']
    pb = re.findall(r'^- \*\*(.+?)\*\*', six, flags=re.M)
    chk(pb == order, f'六节 10 条按键序，实为 {pb}')
    cov = [l for l in six.split('\n') if l.startswith('- **2.61 覆盖**')][0]
    chk(cov.count('概率口径') == 1 and cov.count('原始口径') == 1 and '初盘口径' not in cov, '覆盖仅概率/原始两口径')
    hj = [l for l in six.split('\n') if l.startswith('- **怀旧判定**')][0]
    chk('合流第' in hj and '双方皆中' in hj and '判反' in hj, '怀旧判定含合流/双方皆中/判反计数')
    hc = [l for l in six.split('\n') if l.startswith('- **让球**')][0]
    chk('亚盘' in hc and '大小' in hc and '半全场' not in hc, '让球行含亚盘+大小、无半全场')
    ts = [l for l in six.split('\n') if l.startswith('- **技术统计**')][0]
    tp = [ts.find(k) for k in ['射门', '射正', '危险进攻', '控球', '角球']]
    chk(all(p > 0 for p in tp) and tp == sorted(tp), '技术统计按 射门/射正/危险进攻/控球/角球 顺序')
    chk('**本场最该记的一条**' in six and '它同时说明：' in six, '最该记一条含「它同时说明：」')
    chk(len(re.findall(r'^[1-3]\. ', six, flags=re.M)) == 3, '编号观点 3 条（基准稿为 3 条）')
    chk('台账已写入 `2.61取数台账.csv`' in six, '台账落句在末')
    print(f'文件：{path}')
    for o in ok: print('PASS ', o)
    for b in bad: print('FAIL ', b)
    print('-' * 46)
    print(f'严格项 {len(ok)+len(bad)}｜通过 {len(ok)}｜失败 {len(bad)}｜结论 {"PASS" if not bad else "FAIL"}')
    return 0 if not bad else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
