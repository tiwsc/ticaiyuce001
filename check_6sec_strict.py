#!/usr/bin/env python3
# 六节严格校验：按 fid 1428563 锁定版逐行比对，防止“结构过、数值/版式错”
import sys, re

def secs(t):
    parts = re.split(r'^## ', t, flags=re.M)
    d = {}
    for p in parts[1:]:
        name = p.split('\n', 1)[0].strip()
        d[name] = p
    # 用前缀取节，容忍节名后缀（如“三、怀旧版（英超 v1.1）”）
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
    def chk(cond, label):
        (ok if cond else bad).append(label)
    need = ['一、取数截面', '二、2.61V 三轨表', '三、怀旧版', '四、初盘 → 12:00 → 终盘', '五、基本面四模块', '六、复盘判定']
    chk(all(any(kk.startswith(k) for kk in raw) for k in need), '六个二级节名齐全')
    # 标题
    chk(re.search(r'^# .+ \d+-\d+ .+（.+｜.+｜fid \d+｜半场 \d+-\d+）', t), '标题含赛事/时间/fid/半场')
    # 一节 9 行按键序
    one = s('一、取数截面')
    keys = ['截面时点', '距开球', '家数', '剔除项', '均返', '去水三端', '剔澳门复核', '价位陈旧项', '最低/最高返回率']
    pos = [one.find(k) for k in keys]
    chk(all(p > 0 for p in pos) and pos == sorted(pos), '一节 9 项齐备且按键序')
    chk(one.count('\n|') == 11, '一节表仅 9 行 + 表头分隔')
    # 二节
    two = s('二、2.61V 三轨表')
    chk('λ = 2.70' in two, 'λ=2.70 已标')
    rows = re.findall(r'^\| (?:93\.00|\*\*87\.78\*\*|88\.78) \|', two, flags=re.M)
    chk(len(rows) == 3, '二节三轨 3 行')
    chk('| 主 | 平 | 客 | 主区间 | 平区间 | 客区间 | 半宽 |' in two, '二节 8 列（轨在行、主平客在列）')
    chk('<span style="color:#d00000">' in two and '取数风险备案' in two, '二节红字备案在位')
    chk('①' in two and '⑥' in two, '备案 ①~⑥ 齐备')
    # 三节
    three = s('三、怀旧版')
    for k in ['身价：', '比价', 'ln', '身价项', '赛前排名', '名次差', '名次项', '- p主 =', 'p平 =', 'p客 =', 'pk−pp', '偏差对市场']:
        chk(k in three, f'三节含「{k}」')
    chk(len(re.findall(r'^\| (?:93\.00|\*\*87\.78\*\*|88\.78) \|', three, flags=re.M)) == 3, '三节 3 轨行')
    chk('| 轨 | 主 | 区间 | 平 | 区间 | 客 | 区间 |' in three, '三节 7 列')
    # 四节
    four = s('四、初盘')
    chk('| 机构 | 初盘 | 12:00 截面 | 终盘 | 主端走向 |' in four, '四节 5 列机构表')
    bullets = [re.sub(r'[：:].*', '', l[2:]).replace('**', '').strip() for l in four.split('\n') if l.startswith('- ')]
    chk(bullets == ['断面', '单向大额', '路径'], f'四节仅 3 条（断面/单向大额/路径），实为 {bullets}')
    # 五节
    five = s('五、基本面四模块')
    for k in ['**1）硬实力与阵容**', '**2）状态与主客场**', '**3）历史交锋**', '**4）战术与战意**']:
        chk(k in five, f'五节 {k}')
    m2 = five.split('**2）状态与主客场**')[1].split('**3）历史交锋**')[0]
    chk('近' in m2 and '进' in m2 and '失' in m2, '五节 2) 含近 N 场 + 进失球硬数据')
    m3 = five.split('**3）历史交锋**')[1].split('**4）战术与战意**')[0]
    chk('进' in m3 and '失' in m3 and '大小球' in m3 and '样本' in m3, '五节 3) 含进失球/大小球/样本量')
    chk(not re.search(r'^\|', m2, flags=re.M) and not re.search(r'^\|', m3, flags=re.M), '五节 2)/3) 不用表格摘要替代')
    # 六节
    six = s('六、复盘判定')
    order = ['2.61 覆盖', '2.61 判向', '怀旧判定', 'pk>pp 闸门', '澳门动向', '单向大额', '断面', '让球', '技术统计', '进球']
    pb = re.findall(r'^- \*\*(.+?)\*\*', six, flags=re.M)
    chk(pb == order, f'六节 10 条按键序，实为 {pb}')
    cov = [l for l in six.split('\n') if l.startswith('- **2.61 覆盖**')][0]
    chk(cov.count('概率口径') == 1 and cov.count('原始口径') == 1 and '初盘口径' not in cov, '覆盖仅概率/原始两口径，无第三口径')
    hc = [l for l in six.split('\n') if l.startswith('- **让球**')][0]
    chk('亚盘' in hc and '大小' in hc and '半全场' not in hc, '让球行含亚盘+大小、无半全场')
    ts = [l for l in six.split('\n') if l.startswith('- **技术统计**')][0]
    tp = [ts.find(k) for k in ['射门', '射正', '进攻', '危险进攻', '角球']]
    chk(all(p > 0 for p in tp) and tp == sorted(tp), '技术统计含射门/射正/进攻/危险进攻/角球且按序')
    # 收尾
    chk('**本场最该记的一条**' in six and '它同时说明：' in six, '最该记的一条含「它同时说明：」')
    nums = re.findall(r'^[1-4]\. ', six, flags=re.M)
    chk(len(nums) == 4, '编号观点 4 条')
    chk('台账已写入 `2.61取数台账.csv`' in six, '台账落句在末')
    print(f'文件：{path}')
    for o in ok: print('PASS ', o)
    for b in bad: print('FAIL ', b)
    print('-' * 46)
    print(f'严格项 {len(ok)+len(bad)}｜通过 {len(ok)}｜失败 {len(bad)}｜结论 {"PASS" if not bad else "FAIL"}')
    return 0 if not bad else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
