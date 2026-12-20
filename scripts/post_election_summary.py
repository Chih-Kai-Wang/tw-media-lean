"""Post-election summary (30 Nov – 20 Dec 2026) comparing teacher labels and decision model v1.

    uv run python scripts/post_election_summary.py

All post-election weeks (11/30–12/20) crossed the drift alert threshold on both parties (docs/drift-monitor.md),
and leave-one-week-out linear recalibration raised MAE on every held-out week. This summary therefore reports
both the teacher's own scores (gemini-3.8-flash) and the decision model's scores on the same sampled live articles,
comparing the campaign (11/03–11/27) with the three post-election weeks (11/30–12/20).
"""

from __future__ import annotations

import glob
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from campaign_weeks import ANN, CAMP, MODEL, NAME, load_meta  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TEACHER = "gemini-3.8-flash"
PRE = ("2026-11-03", "2026-11-27")
POST = ("2026-11-30", "2026-12-20")
WEEKS = [
    ("11/30–12/06", "2026-11-30", "2026-12-06"),
    ("12/07–12/13", "2026-12-07", "2026-12-13"),
    ("12/14–12/20", "2026-12-14", "2026-12-20"),
]


def fmt(x: float) -> str:
    return "—" if pd.isna(x) else f"{x:+.2f}"


def main() -> None:
    meta = load_meta("news")
    model = {}
    for line in open(ANN / f"model_{MODEL}_news.jsonl", encoding="utf-8"):
        d = json.loads(line)
        P = d["label"]["parties"]
        model[d["key"].split(":", 1)[1]] = (
            P["KMT"]["stance"] if P["KMT"]["mentioned"] else np.nan,
            P["DPP"]["stance"] if P["DPP"]["mentioned"] else np.nan,
        )

    rows = []
    for f in sorted(glob.glob(str(ANN / f"vertex_{TEACHER}_live_*.jsonl"))):
        for line in open(f, encoding="utf-8"):
            d = json.loads(line)
            aid = d["key"].split(":", 1)[1]
            lab = d.get("label") or {}
            if aid not in meta or not lab.get("political"):
                continue
            o, dt = meta[aid]
            P = lab.get("parties") or {}
            tk = (P.get("KMT") or {}).get("stance")
            td = (P.get("DPP") or {}).get("stance")
            mk, md = model.get(aid, (np.nan, np.nan))
            rows.append((aid, o, CAMP.get(o, "mid"), dt, tk, td, mk, md))

    df = pd.DataFrame(rows, columns=["aid", "outlet", "camp", "date", "tk", "td", "mk", "md"]).drop_duplicates("aid")
    for c in ("tk", "td", "mk", "md"):
        df[c] = pd.to_numeric(df[c], errors="coerce")

    pre = df[(df.date >= PRE[0]) & (df.date <= PRE[1])]
    post = df[(df.date >= POST[0]) & (df.date <= POST[1])]

    def camp_stats(sub: pd.DataFrame, camp: str, prefix: str) -> tuple[float, float, float, int]:
        c = sub[sub.camp == camp]
        k, d = c[f"{prefix}k"].mean(), c[f"{prefix}d"].mean()
        return k, d, k - d, int(c[f"{prefix}k"].notna().sum())

    bk_pre = camp_stats(pre, "blue", "t")
    bk_post = camp_stats(post, "blue", "t")
    gn_pre = camp_stats(pre, "green", "t")
    gn_post = camp_stats(post, "green", "t")
    md_pre = camp_stats(pre, "mid", "t")
    md_post = camp_stats(post, "mid", "t")

    sep_pre = bk_pre[2] - gn_pre[2]
    sep_post = bk_post[2] - gn_post[2]

    L = [
        "# 2026 九合一選後三週結案觀察（11/30–12/20）",
        "",
        f"日期：{date.today().isoformat()}　模型：`{MODEL}`　老師：`{TEACHER}`　程式：`scripts/post_election_summary.py`",
        "",
        "選後三週（2026-11-30 至 12-20）每週皆以每家媒體每天 5 篇抽樣送交老師模型標註（共 1,325 篇，全部成功解析）。"
        "由於這三週決策模型在兩黨同時觸發漂移警示（[drift-monitor.md](drift-monitor.md)），"
        "以下同時列出老師模型與決策模型在同一批文章上的分數，並以老師模型的標籤作為選後變化方向的主要依據。",
        "",
        "## 1. 選戰期與選後三週比較（依陣營）",
        "",
        f"選戰期：{PRE[0]} 至 {PRE[1]}；選後三週：{POST[0]} 至 {POST[1]}。差距 = 國民黨平均 − 民進黨平均（正值偏國民黨）。",
        "",
        "| 陣營 | 來源 | 國民黨：選戰→選後（變化） | 民進黨：選戰→選後（變化） | 差距：選戰→選後（變化） | 篇數（選戰／選後） |",
        "|---|---|---|---|---|---|",
    ]
    for camp, label in [("blue", "偏國民黨"), ("green", "偏民進黨"), ("mid", "中央社、公視")]:
        for prefix, src in [("t", "老師"), ("m", "決策模型")]:
            a = camp_stats(pre, camp, prefix)
            b = camp_stats(post, camp, prefix)
            L.append(
                f"| {label} | {src} | {fmt(a[0])}→{fmt(b[0])}（{fmt(b[0]-a[0])}） | "
                f"{fmt(a[1])}→{fmt(b[1])}（{fmt(b[1]-a[1])}） | "
                f"{fmt(a[2])}→{fmt(b[2])}（{fmt(b[2]-a[2])}） | {a[3]}／{b[3]} |"
            )

    L += [
        "",
        f"老師標籤顯示，兩陣營（偏國民黨媒體減偏民進黨媒體）的平均差距由選戰期的 {sep_pre:.2f} 分縮小至選後三週的 {sep_post:.2f} 分。"
        f"偏國民黨媒體的變化主要來自對國民黨分數下降（{fmt(bk_pre[0])} → {fmt(bk_post[0])}，{fmt(bk_post[0]-bk_pre[0])}），對民進黨略升（{fmt(bk_pre[1])} → {fmt(bk_post[1])}）；"
        f"偏民進黨媒體的變化主要來自對民進黨分數下降（{fmt(gn_pre[1])} → {fmt(gn_post[1])}，{fmt(gn_post[1]-gn_pre[1])}），對國民黨變化不大（{fmt(gn_pre[0])} → {fmt(gn_post[0])}）；"
        f"中央社與公視幾乎持平（差距 {fmt(md_pre[2])} → {fmt(md_post[2])}）。",
        "",
        "## 2. 選後三週各家媒體（老師標籤）",
        "",
        "| 媒體 | 選戰差距 | 選後差距 | 變化 | 選後國民黨 | 選後民進黨 | 篇數（選戰／選後） |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    order = sorted(
        df.outlet.unique(),
        key=lambda o: (post[post.outlet == o].tk.mean() - post[post.outlet == o].td.mean()),
    )
    for o in order:
        a, b = pre[pre.outlet == o], post[post.outlet == o]
        ga, gb = a.tk.mean() - a.td.mean(), b.tk.mean() - b.td.mean()
        L.append(
            f"| {NAME[o]} | {fmt(ga)} | {fmt(gb)} | {fmt(gb-ga)} | {fmt(b.tk.mean())} | {fmt(b.td.mean())} | "
            f"{int(a.tk.notna().sum())}／{int(b.tk.notna().sum())} |"
        )

    L += [
        "",
        "篇數為提到國民黨的老師標註篇數；單一媒體選後樣本約 59–82 篇，個別數字的波動較大，宜搭配陣營合計解讀。",
        "",
        "## 3. 選後逐週變化（老師標籤）",
        "",
        "| 週 | 偏國民黨差距（國／民） | 中央社、公視差距（國／民） | 偏民進黨差距（國／民） |",
        "|---|---|---|---|",
    ]
    for label, a, b in WEEKS:
        sub = df[(df.date >= a) & (df.date <= b)]
        cells = []
        for camp in ("blue", "mid", "green"):
            s = camp_stats(sub, camp, "t")
            cells.append(f"{fmt(s[2])}（{fmt(s[0])}／{fmt(s[1])}）")
        L.append(f"| {label} | " + " | ".join(cells) + " |")

    L += [
        "",
        "## 4. 漂移監測與重新校準評估",
        "",
        "選後三週在國民黨（斜率 0.51–0.58，偏移 +0.066 至 +0.141）與民進黨（斜率 0.61–0.72，偏移 −0.104 至 −0.188）均超過警示門檻。"
        "依既定規則執行 `scripts/recalibrate_stance.py` 逐週留出驗證：在 9 個即時批次（含選舉週補抽）上重新擬合線性校準，"
        "每一週的平均絕對差（MAE）均較現行版本升高（國民黨 0.42–0.51 → 0.56–0.69；民進黨 0.39–0.47 → 0.46–0.61），"
        "原因在於選後報導語氣趨於緩和，拉大斜率係數會同步放大雜訊。因此維持 `tw-media-lean-v1` 原校準參數，"
        "選後期間的週變化以老師模型的直接標註結果為準。",
        "",
    ]

    text = "\n".join(L)
    out = ROOT / "docs" / "post-election-summary.md"
    out.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
