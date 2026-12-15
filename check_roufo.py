#!/usr/bin/env python3
# 复盘版式校验｜基准＝复盘_柔佛-布里兰.md（用户指定“跟这个一模一样”）
import sys, re

BULLETS = ['2.61 覆盖', '2.61 判向', '怀旧判定', 'pk>pp 闸门', '澳门动向', '单向大额', '断面', '让球', '技术统计', '进球']
ONE = ['截面时点', '距开球', '家数', '剔除项', '均返', '去水三端', '剔澳门复核', '价位陈旧项', '最低/最高返回率']

def split(t):
    d = {}
    for p in re.split(r'^## ', t, flags=re.M)[1:]:
        d[p.split('\n', 1)[0].strip()] = p
    return d

def get(d, pre):
    for k, v in d.items():
        if k.startswith(pre):
            return v
    raise KeyError(pre)

def main(path, nsect):
    t = open(path, encoding='utf-8').read()
    d = split(t)
    ok, bad = [], []
    def chk(c, lab):
        (ok if c else bad).append(lab)
    chk(re.match(r'^# \S.*（.+?第\s*\d+\s*轮｜\d{4}-\d\d-\d\d \d\d:\d\d｜fid \d+｜半场 \d+-\d+）$', t.split('\n')[0]), '抬头＝H1（赛事·轮次｜日期时分｜fid｜半场）')
    chk(all(any(k.startswith(x) for k in d) for x in ['一、取数截面', '二、2.61V 三轨表', '三、怀旧版', '四、初盘', '五、基本面四模块', '六、复盘判定']), '六个二级节名齐全')
    one = get(d, '一、取数截面')
    rows = [l.split('|')[1].strip() for l in one.split('\n') if l.startswith('| ') and not l.startswith('|---')][1:]
    chk(rows == ONE, f'一节 9 行键序（实为 {rows}）')
    chk(re.search(r'\| 均返 \| \*\*[\d.]+%\*\*（区间 [\d.]+~[\d.]+）', one), '均返带「（区间 a~b）」')
    chk(re.search(r'\| 剔澳门复核 \| [\d.]+ / [\d.]+ / [\d.]+（[^|]*主端 [−+±]?[\d.]+pp）', one), '剔澳门复核带三端与主端差')
    two = get(d, '二、2.61V 三轨表')
    chk('`λ = 2.70 基准线，不参与定价`' in two, 'λ=2.70 声明行')
    chk('| 轨 | 主 | 平 | 客 | 主区间 | 平区间 | 客区间 | 半宽 |' in two, '二节 8 列表头（轨在行）')
    chk(re.findall(r'^\| (?:\*\*)?(93\.00|87\.78|88\.78)(?:\*\*)? \|', two, flags=re.M) == ['93.00', '87.78', '88.78'], '二节 93.00/87.78/88.78 三行有序')
    chk(len(re.findall(r'\| [\d.]+ / [\d.]+ / [\d.]+% \|', two)) == 3, '半宽列一格三值「a / b / c%」')
    chk('<span style="color:#d00000">**取数风险备案**' in two, '红字取数风险备案在位')
    chk(len(re.findall(r'[①②③④⑤⑥⑦]', two.split('取数风险备案')[1])) >= 6, '备案 ①~⑦ ≥6 条')
    three = get(d, '三、怀旧版')
    chk(three.count('| 轨 | 主 | 区间 | 平 | 区间 | 客 | 区间 |') == 1, '三节 7 列表头')
    chk(len(re.findall(r'^\| (?:\*\*)?(93\.00|87\.78|88\.78)(?:\*\*)? \|', three, flags=re.M)) == 3, '三节三轨 3 行')
    for k in ['身价：', 'p主 = 40.12', 'p平 =', 'p客 =', 'pk−pp', '偏差对市场']:
        chk(k in three, f'三节含「{k}」')
    chk(len([l for l in three.split('\n') if l.startswith('- ')]) == 3, '三节 3 条 bullet')
    four = get(d, '四、初盘')
    chk('| 机构 | 初盘 | 12:00 截面 | 终盘 | 主端走向 |' in four, '四节 5 列表头')
    n = len([l for l in four.split('\n') if re.match(r'\| .+ \| .*\d\.\d\d/\d\.\d\d/\d\.\d\d.*\|', l)])
    chk(n == nsect, f'四节机构行数＝{nsect} 家（实为 {n}）')
    chk(len([l for l in four.split('\n') if l.startswith('- ')]) == 3, '四节 3 条 bullet（断面/单向大额/路径）')
    five = get(d, '五、基本面四模块')
    for k in ['**1）硬实力与阵容**', '**2）状态与主客场**', '**3）历史交锋**', '**4）战术与战意**']:
        chk(k in five, f'五节 {k}')
    chk(not re.search(r'^\|', five, flags=re.M), '五节不用表格摘要')
    six = get(d, '六、复盘判定')
    lbs = re.findall(r'^- \*\*(.+?)\*\*', six, flags=re.M)
    chk(lbs == BULLETS, f'六节 10 条按键序（实为 {lbs}）')
    chk('**本场最该记的一条**' in six and '它同时说明：' in six, '最该记一条含「它同时说明：」')
    chk(len(re.findall(r'^[1-4]\. ', six, flags=re.M)) == 4, '编号观点 4 条')
    chk('台账已写入 `2.61取数台账.csv`' in six, '台账落句在末')
    chk('主胜（' in six and '→ 实际' in six, '判向写成「主胜（…）→ 实际 …」')
    chk(six.count('概率口径') == 1 and six.count('原始口径') == 1 and '初盘口径' in six, '覆盖三口径各一次')
    print(f'文件：{path}｜机构行 {nsect} 家')
    for o in ok: print('PASS ', o)
    for b in bad: print('FAIL ', b)
    print('-' * 50)
    print(f'项数 {len(ok)+len(bad)}｜通过 {len(ok)}｜失败 {len(bad)}｜结论 {"PASS" if not bad else "FAIL"}')
    return 0 if not bad else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1], int(sys.argv[2])))
