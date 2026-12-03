# Copyright 2026 上架說清楚文案
# SPDX-License-Identifier: Apache-2.0
#
"""字錯率（CER）：比較參考稿與 SRT 文字（去標點與空白）。"""
import sys, re, difflib
def norm(s): return re.sub(r"[\s，。！？；、：,.!?;:「」『』（）()﹑﹐﹒]", "", s)
ref = norm(open(sys.argv[1], encoding="utf-8").read())
srt = open(sys.argv[2], encoding="utf-8").read()
hyp = norm("".join(l for l in srt.splitlines() if l.strip() and not l.strip().isdigit() and "-->" not in l))
def lev(a, b):
    p = list(range(len(b)+1))
    for i, x in enumerate(a, 1):
        c = [i]
        for j, y in enumerate(b, 1): c.append(min(p[j]+1, c[-1]+1, p[j-1]+(x != y)))
        p = c
    return p[-1]
d = lev(ref, hyp); print(f"ref {len(ref)} chars, hyp {len(hyp)} chars, edit distance {d}, CER {d/len(ref):.1%}")
sm = difflib.SequenceMatcher(None, ref, hyp)
for tag,i1,i2,j1,j2 in sm.get_opcodes():
    if tag != "equal": print(f"  {tag}: 參考「{ref[i1:i2]}」→ 辨識「{hyp[j1:j2]}」")
