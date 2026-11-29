"""A first look back at the 2026 local-election campaign (docs/election-2026.md).

    uv run python scripts/election_wrapup.py

Live articles only for 2026 (from 2026-10-31), decision model v1, articles it calls political, KMT and DPP stance.
Compares each outlet's whole campaign with the same months of the 2022 local election (historical sample),
the final week with the weeks before it, and polling day and the day after with the campaign.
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
from campaign_weeks import ANN, CAMP, LIVE_FIRST, MODEL, NAME, OWN, add_cols, load_model  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
VOTE = "2026-11-28"
FINAL = ("2026-11-23", "2026-11-27")  # the last five days before the vote
EARLIER = (LIVE_FIRST, "2026-11-22")
MIN_N = 20
# Title words for the two kinds of coverage in section 4. Crude on purpose: anyone can check them by hand.
POLICY = r"政見|政績|政策|建設|承諾|發表會|願景|預算|交通|托育|育兒|長照|住宅|捷運|補助|產業|施政|規劃|藍圖|計畫|方案"
ATTACK = (r"爆料|弊|貪|黑金|違法|起訴|涉嫌|涉案|抹黑|造謠|假訊息|醜聞|說謊|風波|爭議|打臉|嗆|轟|批|狠酸|酸|罵|告|收押|搜索|"
          r"偵辦|檢舉|賄|買票|脫黨|案")
POLICY_TOPICS = {"cross_strait", "foreign_defense", "economy", "energy_environment", "social_welfare"}


def campaign_titles() -> pd.DataFrame:
    """Live political articles before the vote with title, model topic and KMT/DPP stance."""
    title = {}
    for f in glob.glob(str(ROOT / "data" / "raw" / "news_*" / "*.jsonl")):
        outlet = Path(f).parent.name.split("_", 1)[1]
        for line in open(f, encoding="utf-8"):
            r = json.loads(line)
            if r.get("id") and LIVE_FIRST <= (r.get("published") or "")[:10] < VOTE:
                title[r["id"]] = (outlet, r.get("title") or "")
    rows = []
    for line in open(ANN / f"model_{MODEL}_news.jsonl", encoding="utf-8"):
        d = json.loads(line)
        aid = d["key"].split(":", 1)[1]
        if d["probs"]["political"][1] < 0.5 or aid not in title:
            continue
        P = d["label"]["parties"]
        rows.append((aid, *title[aid], d["label"]["topic"], P["KMT"]["stance"] if P["KMT"]["mentioned"] else None,
                     P["DPP"]["stance"] if P["DPP"]["mentioned"] else None))
    df = pd.DataFrame(rows, columns=["aid", "outlet", "title", "topic", "kmt", "dpp"]).drop_duplicates("aid")
    df["camp"] = df.outlet.map(CAMP)
    df["policy"] = df.title.str.contains(POLICY)
    df["attack"] = df.title.str.contains(ATTACK)
    return df


def f(x: float) -> str:
    return "—" if pd.isna(x) else f"{x:+.2f}"


def gap(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("outlet").agg(kmt=("kmt", "mean"), dpp=("dpp", "mean"), nk=("kmt", "count"), nd=("dpp", "count"))
    g["gap"] = g.kmt - g.dpp
    g.loc[(g.nk < MIN_N) | (g.nd < MIN_N), ["gap", "kmt", "dpp"]] = np.nan
    return g


def between(df: pd.DataFrame, a: str, b: str) -> pd.DataFrame:
    return df[(df.date >= a) & (df.date <= b)]


def main() -> None:
    live = add_cols(load_model("news"))
    live = live[live.date >= LIVE_FIRST]
    hist = add_cols(load_model("hist"))
    h22 = hist[(hist.date >= "2022-10-01") & (hist.date <= "2022-11-25")]  # 2022 vote: 26 November

    camp = gap(between(live, LIVE_FIRST, "2026-11-27"))
    old = gap(h22)
    early, final = gap(between(live, *EARLIER)), gap(between(live, *FINAL))
    after = gap(between(live, VOTE, "2026-11-29"))
    order = camp.gap.sort_values().index

    out = [
        "# 2026 九合一選戰：媒體報導的初步整理",
        "",
        f"日期：{date.today().isoformat()}　模型：`tw-media-lean-v1`　程式：`scripts/election_wrapup.py`",
        "",
        "投票日為 2026 年 11 月 28 日。依中央社 11 月 29 日的整理，22 個縣市長中國民黨 11 席、民進黨 10 席、無黨籍 1 席，"
        "民進黨取得台中、新竹縣與嘉義市，國民黨守住台北、新北、基隆與桃園；花蓮與雲林將驗票。",
        "",
        f"以下只用即時收集的文章（{LIVE_FIRST} 起），只計決策模型判為政治新聞的文章，分數為「國民黨 − 民進黨」，正值偏國民黨。"
        "決策模型在即時文章上給國民黨的分數比老師高約 0.1 分，各週不同（[drift-monitor.md](drift-monitor.md)）；"
        "選舉週的老師抽樣在 11 月 30 日送出，這份整理之後會再核對。",
        "",
        "## 1. 整個選戰期間，和 2022 年比",
        "",
        f"2026 年為 {LIVE_FIRST} 到投票前一天；2022 年為歷史抽樣的 10 月 1 日到投票前一天（11 月 25 日）。"
        f"每格至少要有 {MIN_N} 篇提到兩黨的文章。",
        "",
        "| 媒體 | 2026 | 篇數 | 2022 | 篇數 | 差 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for o in order:
        a, b = camp.gap.get(o, np.nan), old.gap.get(o, np.nan)
        out.append(f"| {NAME[o]} | {f(a)} | {int(camp.nk.get(o, 0)):,} | {f(b)} | {int(old.nk.get(o, 0)):,} | {f(a - b)} |")
    both = pd.concat([camp.gap, old.gap], axis=1, keys=["a", "b"]).dropna()
    rho = both.a.rank().corr(both.b.rank())
    out += ["", f"兩次選舉都有資料的 {len(both)} 家，排序的 Spearman 相關為 {rho:.2f}。篇數為提到國民黨的篇數。", "",
            "各家的相對位置和四年前幾乎一樣。個別數值的差要保守看：2022 年來自歷史抽樣，2026 年來自即時收集，"
            "兩種收集方式抓到的文章組成不同（[source-switch.md](source-switch.md)），決策模型在即時文章上也偏向國民黨約 0.1 分；"
            "2022 年三立、鏡週刊、公視的篇數太少，差值不可靠。", ""]

    out += ["## 2. 最後一週", "",
            f"投票前五天（{FINAL[0][5:].replace('-', '/')}–{FINAL[1][5:].replace('-', '/')}）和之前（"
            f"{EARLIER[0][5:].replace('-', '/')}–{EARLIER[1][5:].replace('-', '/')}）比較。", "",
            "| 媒體 | 之前 | 最後一週 | 變化 | 國民黨分數變化 | 民進黨分數變化 |", "|---|---:|---:|---:|---:|---:|"]
    for o in order:
        out.append(f"| {NAME[o]} | {f(early.gap.get(o))} | {f(final.gap.get(o))} | {f(final.gap.get(o) - early.gap.get(o))} | "
                   f"{f(final.kmt.get(o) - early.kmt.get(o))} | {f(final.dpp.get(o) - early.dpp.get(o))} |")
    out += ["", "13 家中有 12 家在最後一週往民進黨方向移動，其中 9 家移動 0.09–0.17 分：偏民進黨的媒體對民進黨更友善，"
            "偏國民黨的媒體對國民黨的分數下降。這個幅度和模型逐週的偏差（約 0.1 分）相當，"
            "要等選舉週的老師抽樣核對後才能確定。", ""]

    out += ["## 3. 投票日與隔天", "",
            "11 月 28、29 日（29 日只到收集當下）和整個選戰期間比較。篇數少，只看方向。", "",
            "| 媒體 | 選戰期間 | 投票日與隔天 | 國民黨分數變化 | 民進黨分數變化 | 篇數 |", "|---|---:|---:|---:|---:|---:|"]
    for o in order:
        out.append(f"| {NAME[o]} | {f(camp.gap.get(o))} | {f(after.gap.get(o))} | {f(after.kmt.get(o) - camp.kmt.get(o))} | "
                   f"{f(after.dpp.get(o) - camp.dpp.get(o))} | {int(after.nk.get(o, 0))} |")
    for c, label in (("blue", "偏國民黨的媒體"), ("green", "偏民進黨的媒體")):
        a = between(live[live.camp == c], VOTE, "2026-11-29")
        b = between(live[live.camp == c], LIVE_FIRST, "2026-11-27")
        out.append("")
        out.append(f"{label}合併：國民黨分數 {f(b.kmt.mean())} → {f(a.kmt.mean())}，民進黨分數 {f(b.dpp.mean())} → {f(a.dpp.mean())}。")
    out += ["", "投票日與隔天，各陣營對另一個政黨的分數明顯上升：偏民進黨的媒體對國民黨上升約 0.3 分，"
            "偏國民黨的媒體對民進黨上升約 0.2 分（中天 +0.55、中國時報 +0.39），對自己偏好政黨的分數則持平或下降，"
            "所以有資料的 12 家，兩黨分數差全部縮小。選後報導以勝選感言、敗選致詞與互相祝賀為主，語氣比選戰期間緩和。"
            "11 月 28、29 日是週六、週日，週末兩黨分數都會上升約 0.05–0.15 分（[campaign-weeks.md](campaign-weeks.md) 第 3 節），"
            "但這裡另一個政黨的上升幅度大得多，偏好政黨又沒有跟著上升，所以週末效應解釋不了。"
            "29 日的資料只到收集當下，數字會再變。", ""]
    # what the negative coverage of the other party is about
    t = campaign_titles()
    out += ["## 4. 負面報導談的是什麼", "",
            f"投票前的選戰期間（{LIVE_FIRST[5:].replace('-', '/')}–11/27）共 {len(t):,} 篇政治新聞。依標題用字分成兩類："
            "「政見政績」為標題含政見、政績、政策、建設、預算、交通、長照、住宅等詞；"
            "「攻防爭議」為標題含爆料、弊、涉案、抹黑、爭議、打臉、嗆、轟、批、告、賄等詞（完整詞表見程式）。"
            f"全部政治新聞中，標題屬於政見政績的占 {100 * t.policy.mean():.0f}%，屬於攻防爭議的占 {100 * t.attack.mean():.0f}%。", "",
            "| 陣營 | 報導的政黨 | 強烈負面（≤ −1）中攻防爭議 | 強烈負面中政見政績 | 平均分數：攻防爭議標題 | 平均分數：政見政績標題 |",
            "|---|---|---:|---:|---:|---:|"]
    for camp, label in (("blue", "偏國民黨"), ("green", "偏民進黨")):
        own = OWN[camp]
        for party, who in (("dpp" if own == "kmt" else "kmt", "另一黨"), (own, "自己偏好的黨")):
            s = t[(t.camp == camp) & t[party].notna()]
            neg = s[s[party] <= -1]
            out.append(f"| {label} | {who} | {100 * neg.attack.mean():.0f}% | {100 * neg.policy.mean():.0f}% | "
                       f"{f(s[s.attack][party].mean())} | {f(s[s.policy][party].mean())} |")
    mt = {}
    for camp in ("blue", "green"):
        own = OWN[camp]
        oth = "dpp" if own == "kmt" else "kmt"
        s = t[(t.camp == camp) & t[oth].notna()]
        neg = s[s[oth] <= -1]
        grp = neg.topic.map(lambda x: "scandal" if x == "justice_scandal" else "election" if x == "election"
                            else "policy" if x in POLICY_TOPICS else "other")
        mt[camp] = grp.value_counts(normalize=True)
    out += ["",
            "對另一黨強烈負面的報導，四成多的標題是攻防爭議，提到政見政績的約一成；標題談政見政績時，各陣營對另一黨的分數溫和得多。對自己偏好政黨的負面報導組成相同，只是篇數少得多（約為對另一黨的五分之一）。"
            "用決策模型標的議題類別看，對另一黨強烈負面的報導多數歸在「選舉」類"
            f"（偏國民黨的媒體 {100 * mt['blue'].get('election', 0):.0f}%、偏民進黨的媒體 {100 * mt['green'].get('election', 0):.0f}%），"
            f"歸在「司法與弊案」類的只有 {100 * mt['blue'].get('scandal', 0):.0f}% 與 {100 * mt['green'].get('scandal', 0):.0f}%；"
            "負面報導的主體是選戰中的攻防與爭議，正式的弊案新聞量不大，但每篇最負面。",
            "",
            "限制：標題詞表很粗，「批」「嗆」也會抓到一般的政策交鋒，也有不少標題兩類都不屬於；議題類別由決策模型判斷。"
            "這一節只描述報導本身；選民是否因此比較熟悉候選人的爭議、比較不熟悉政績，需要民調或調查資料才能檢驗，本研究沒有這類資料。", ""]
    (ROOT / "docs" / "election-2026.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
