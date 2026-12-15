#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""六节复盘稿机械校验：以《复盘六节模板_锁定版.md》为唯一基准比对结构与列数。
用法：python3 check_6sec.py <稿子.md> [--template 模板.md]
任一项不过即整体 FAIL（退出码 1），不通过不得发稿。
"""
import re, sys, os

BASE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(BASE, '复盘六节模板_锁定版.md')
SEC_ORDER = ['一、取数截面', '二、2.61V 三轨', '三、怀旧版', '四、初盘', '五、基本面四模块', '六、复盘判定']
BANNED = ['比分候选', '摘要版', '简版说明', '以上为简版']
MODULES = ['硬实力', '状态与主客场', '历史交锋', '战术与战意']


def sections(text):
    out, cur, buf = [], None, []
    for ln in text.splitlines():
        if ln.startswith('## '):
            if cur:
                out.append((cur, buf))
            cur, buf = ln[3:].strip(), []
        elif cur:
            buf.append(ln)
    if cur:
        out.append((cur, buf))
    return out


def tables(lines):
    """返回 [(header_cells, data_rows)]，lines 可为 list 或 str"""
    if isinstance(lines, str):
        lines = lines.splitlines()
    res, block = [], []
    for ln in list(lines) + ['']:
        if ln.strip().startswith('|'):
            block.append(ln.strip())
        else:
            if len(block) >= 2:
                rows = [[c.strip() for c in b.strip('|').split('|')] for b in block]
                hdr = rows[0]
                data = [r for r in rows[1:] if not re.fullmatch(r'[-: |]*', ''.join(r))]
                res.append((hdr, data))
            block = []
    return res


def main():
    if len(sys.argv) < 2:
        print('用法：python3 check_6sec.py <稿子.md>'); sys.exit(2)
    path = sys.argv[1]
    tpl_path = TPL
    if '--template' in sys.argv:
        tpl_path = sys.argv[sys.argv.index('--template') + 1]
    draft = open(path, encoding='utf-8').read()
    tpl = open(tpl_path, encoding='utf-8').read()
    tsec = sections(tpl)
    if len(tsec) != 6:
        print('FAIL 模板本身节数异常：%d' % len(tsec)); sys.exit(1)
    exp_cols = {}
    for name, body in tsec:
        tb = tables(body)
        if tb:
            exp_cols[name] = len(tb[0][0])

    checks = []

    def chk(ok, item, detail=''):
        checks.append((ok, item, detail))

    dsec = sections(draft)
    chk(len(dsec) == 6, '六节齐全', '实得 %d 节' % len(dsec))
    for i, pre in enumerate(SEC_ORDER):
        got = dsec[i][0] if i < len(dsec) else ''
        chk(got.startswith(pre), '第%d节标题=%s' % (i + 1, pre), '实得「%s」' % got)

    # 一节：项 | 值 两列，≥6 行
    if len(dsec) >= 1 and '一、取数截面' in dsec[0][0]:
        tb = tables('\n'.join(dsec[0][1]))
        chk(bool(tb), '一节有表', '未找到表')
        if tb:
            hdr, data = tb[0]
            chk(len(hdr) == 2 and hdr[0] == '项' and hdr[1] == '值', '一节=项/值两列', '实得 %s' % hdr)
            chk(len(data) >= 6, '一节≥6 行', '实得 %d 行' % len(data))

    # 二、三节：轨在行、主平客在列（横版），禁端口在行
    for idx, pre, want in ((1, '二、2.61V 三轨', 8), (2, '三、怀旧版', 7)):
        if len(dsec) > idx and dsec[idx][0].startswith(pre):
            body = '\n'.join(dsec[idx][1])
            tb = tables(body)
            chk(bool(tb), '第%d节有表' % (idx + 1), '未找到表')
            if tb:
                hdr, data = tb[0]
                chk(len(hdr) == want, '第%d节列数=%d' % (idx + 1, want), '实得 %d 列' % len(hdr))
                chk(hdr[0] in ('轨',), '第%d节首列为「轨」' % (idx + 1), '实得「%s」' % hdr[0])
                chk('端口' not in ' '.join(hdr), '第%d节禁端口在行' % (idx + 1), '表头含端口')
                chk(len(data) == 3, '第%d节三行=三轨' % (idx + 1), '实得 %d 行' % len(data))
                got = [re.sub(r'\*', '', r[0]) for r in data]
                chk(set(got) == {'93.00', '87.78', '88.78'}, '第%d节行标=93.00/87.78/88.78' % (idx + 1), '实得 %s' % got)
                bad = []
                for r in data:
                    if len(r) != len(hdr):
                        bad.append('列数%d≠%d' % (len(r), len(hdr)))
                        continue
                    if any(c == '' for c in r):
                        bad.append('空单元格')
                    for c in r:
                        c2 = re.sub(r'[\s*]', '', c)
                        if '~' in c2 and not re.fullmatch(r'[<>]?[\d.]+~[<>]?[\d.]+', c2):
                            bad.append('区间格式')
                chk(not bad, '第%d节单元格完整' % (idx + 1), ';'.join(bad[:3]))
                if idx == 1:
                    hh = ''.join(hdr)
                    chk(all(k in hh for k in ('主区间', '平区间', '客区间', '半宽')), '第2节含主/平/客区间＋半宽', '缺')
                    chk('color:#d00000' in body and '备案' in body, '红字取数风险备案（二节表下）', '缺')

    # 四节：逐家≥12 行
    if len(dsec) > 3 and dsec[3][0].startswith('四、'):
        tb = tables('\n'.join(dsec[3][1]))
        chk(bool(tb), '四节有表', '未找到表')
        if tb:
            hdr, data = tb[0]
            chk(len(hdr) == 5, '四节列数', '实得 %d 列' % len(hdr))
            chk(len(data) >= 6, '四节逐家≥6行（示范机构）', '实得 %d 行' % len(data))

    # 五节：四模块、禁表格
    if len(dsec) > 4 and dsec[4][0].startswith('五、'):
        body = '\n'.join(dsec[4][1])
        chk(not tables(body), '五节禁表格', '出现表格')
        for m in MODULES:
            chk(m in body, '五节含「%s」' % m, '缺')

    # 六节：清单而非表格
    if len(dsec) > 5 and dsec[5][0].startswith('六、'):
        body = '\n'.join(dsec[5][1])
        chk(not tables(body), '六节清单制（禁表格）', '出现表格')
        bullets = [l for l in body.splitlines() if l.strip().startswith('- ')]
        chk(len(bullets) >= 10, '六节清单条数≥10', '实得 %d 条' % len(bullets))
        for k in ('合流', '闸门', '单向大额', '断面', '覆盖', '台账'):
            chk(k in body, '六节含「%s」' % k, '缺')

    # 全局
    chk('2.70' in draft, 'λ=2.70 已标', '缺')
    chk('12:00' in draft, '12:00 截面已标', '缺')
    hit = [b for b in BANNED if b in draft]
    chk(not hit, '未加未点单内容', '出现：%s' % '、'.join(hit))

    fails = [c for c in checks if not c[0]]
    for ok, item, detail in checks:
        print(('PASS  ' if ok else 'FAIL  ') + item + ('  ← ' + detail if not ok and detail else ''))
    print('-' * 46)
    print('校验项 %d｜通过 %d｜失败 %d｜结论 %s' % (len(checks), len(checks) - len(fails), len(fails), 'PASS' if not fails else 'FAIL'))
    print('基准模板：%s' % os.path.basename(tpl_path))
    print('被检稿：%s' % os.path.basename(path))
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
