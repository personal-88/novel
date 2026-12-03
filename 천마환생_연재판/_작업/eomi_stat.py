"""연재판 서술문 어미·첫머리 통계. python -I eomi_stat.py <연재판 폴더> [목록.md]"""
import re, sys, glob, os

def sentences(text):
    out = []
    for ln, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if not s or s.startswith('#') or s == '---':
            continue
        if s[0] in '"“\'‘「(':  # 대사·속생각 줄
            out.append((ln, None, ''))
            continue
        for sen in re.split(r'(?<=[.?!])\s+', s):
            sen = sen.strip()
            if sen:
                out.append((ln, sen, sen.split()[0] if sen.split() else ''))
    return out

PAST = re.compile(r'([가-힣])다[.!…]*$')
def is_past(sen):
    if not sen:
        return False
    m = PAST.search(sen)
    if not m:
        return False
    ch = m.group(1)
    code = ord(ch) - 0xAC00
    return 0 <= code < 11172 and code % 28 == 20  # 받침 ㅆ

def main():
    folder = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else None
    tot_n = tot_p = 0
    lines = []
    for f in sorted(glob.glob(os.path.join(folder, '0*화_*.md'))):
        t = open(f, encoding='utf-8').read()
        ss = sentences(t)
        narr = [x for x in ss if x[1]]
        n = len(narr); p = sum(is_past(x[1]) for x in narr)
        runs = []; cur = []
        for ln, sen, first in ss:
            if sen and is_past(sen):
                cur.append(ln)
            else:
                if len(cur) > 5: runs.append((cur[0], cur[-1], len(cur)))
                cur = []
        if len(cur) > 5: runs.append((cur[0], cur[-1], len(cur)))
        iss = len(re.findall(r'있었다|것이었다', '\n'.join(x[1] for x in narr)))
        heads = []; prev = None; c = 0; st = 0
        for ln, sen, first in ss:
            if sen and first == prev and first:
                c += 1
            else:
                if c >= 3: heads.append((st, prev, c))
                prev = first if sen else None; c = 1 if sen else 0; st = ln
        if c >= 3: heads.append((st, prev, c))
        tot_n += n; tot_p += p
        name = os.path.basename(f)
        mx = max([r[2] for r in runs], default=0)
        lines.append(f'## {name}  서술 {n}문장, -었다 {p*100//max(n,1)}%, 6연속 이상 {len(runs)}곳(최대 {mx}), 있었다·것이었다 {iss}, 같은 첫머리 3연속 {len(heads)}곳')
        for a, b, k in runs:
            lines.append(f'- 줄 {a}~{b}: -었다 {k}연속')
        for a, w, k in heads:
            lines.append(f'- 줄 {a}~: "{w}" 로 {k}문장 연속 시작')
    lines.insert(0, f'# 전체: 서술 {tot_n}문장, -었다 {tot_p*100//max(tot_n,1)}%\n')
    s = '\n'.join(lines)
    if out:
        open(out, 'w', encoding='utf-8').write(s)
    print(lines[0])
    for l in lines:
        if l.startswith('## '): print(l)

main()
