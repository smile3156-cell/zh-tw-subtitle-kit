# Copyright 2026 上架說清楚文案
# SPDX-License-Identifier: Apache-2.0
#
"""音/影片 -> 繁體中文 SRT（faster-whisper + OpenCC s2twp）。完全本機、免費。
用法: python make_srt.py 輸入.mp4|wav [--model small] [--lang zh] [--out 輸出.srt] [--max-chars 16]
"""
import argparse, time, resource, os, re
from faster_whisper import WhisperModel
from opencc import OpenCC

def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def _unused_split_line(text, n):
    """字幕太長就在標點或每 n 字切開（中文字幕一行建議 ≤16 字）。"""
    parts = [p for p in re.split(r"(?<=[，。！？；、,.!?;])", text) if p.strip()]
    out = []
    for p in parts:
        while len(p) > n:
            out.append(p[:n]); p = p[n:]
        if p: out.append(p)
    return out or [text]

ap = argparse.ArgumentParser()
ap.add_argument("audio"); ap.add_argument("--model", default="small"); ap.add_argument("--lang", default="zh")
ap.add_argument("--out"); ap.add_argument("--max-chars", type=int, default=16)
ap.add_argument("--prompt", default="以下是繁體中文的句子，使用台灣常用的標點符號。")
a = ap.parse_args()
out = a.out or os.path.splitext(a.audio)[0] + ".srt"
t0 = time.time()
model = WhisperModel(a.model, device="cpu", compute_type="int8", cpu_threads=4)
t1 = time.time()
segs, info = model.transcribe(a.audio, language=a.lang, beam_size=5, vad_filter=True,
                              initial_prompt=a.prompt, word_timestamps=True)
cc = OpenCC("s2twp")
PUNCT = "，。！？；：、,.!?;:﹑﹐﹒﹔﹕﹖﹗「」『』"
def clean(w): return cc.convert(w)
cues = []  # (start, end, text)
for s in segs:
    buf, st, en = "", None, None
    for w in s.words:
        tok = clean(w.word)
        is_p = any(c in PUNCT for c in tok)
        txt = "".join(c for c in tok if c not in PUNCT)
        if txt:
            if st is None: st = w.start
            buf += txt; en = w.end
        # 在標點處或達字數上限時斷句（字幕慣例：不留標點）
        if buf and (is_p or len(buf) >= a.max_chars):
            cues.append((st, en, buf)); buf, st, en = "", None, None
    if buf: cues.append((st, en, buf))
# 太短的 cue 併回前一句
merged = []
for c in cues:
    if merged and len(c[2]) <= 3 and len(merged[-1][2]) + len(c[2]) <= a.max_chars + 2 and c[0] - merged[-1][1] < 0.5:
        m = merged[-1]; merged[-1] = (m[0], c[1], m[2] + c[2])
    else: merged.append(c)
lines = [f"{i}\n{ts(s)} --> {ts(e)}\n{t}\n" for i, (s, e, t) in enumerate(merged, 1)]
open(out, "w", encoding="utf-8").write("\n".join(lines))
t2 = time.time()
rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
print(f"audio {info.duration:.1f}s | load {t1-t0:.1f}s | transcribe {t2-t1:.1f}s | peak RSS {rss:.0f} MB | -> {out}")
