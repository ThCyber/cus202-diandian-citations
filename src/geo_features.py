"""Features from the web GEO literature: quotations, statistics, proper nouns,
answer position (analysis.ipynb, step 3)."""

import re

import numpy as np
import pandas as pd

import encode

QUOTE = r"[“「『\"][^”」』\"\n]{4,60}[”」』\"]"

SOURCE = (r"官网|官網|官方|据[^\s]{0,6}(?:报道|报告|统计|介绍)|來源|来源|openrice|米其林|米芝蓮|米芝莲|"
          r"福布斯|forbes|携程|攜程|booking|tripadvisor|大众点评|大眾點評|排名|排行|榜|荣获|榮獲|获奖|獲獎|冠")

ENTITY = (r"hotel\s*icon|[唯維维]港[荟薈汇匯]|the\s*market|天外天|above\s*&?\s*beyond|green|angsana|悦椿|悅椿|"
          r"timeless|尖沙咀|红磡|紅磡|尖东|尖東|星光大道|科学馆|科學館|太空馆|太空館|博物馆|博物館|k11|海港城|"
          r"维港|維港|红馆|紅館|理工|polyu|godiva|bose|nespresso|appelles|twg|徕芬|西九龙|西九龍|机场|機場")

NUMBER_FACT = "|".join([encode.AMOUNT, encode.CLOCK, encode.PLACE, encode.DATE, r"\d+(?:\.\d+)?\s*(?:分|星|%|％)"])

def add_features(df, body):
    def f(pid):
        title, text = body[pid]
        clean = re.sub(r"#[^#\n]+(?:\[话题\]|\[話題\])#|#[^#\s]+#", "", text)
        size = max(1, len(re.sub(r"\s+", "", clean)))
        facts = {re.sub(r"\s+", "", x.group().lower()) for x in re.finditer(NUMBER_FACT, clean, re.I)}
        ents = len(re.findall(ENTITY, clean, re.I))
        hotel = len(re.findall(encode.HOTEL, title + clean, re.I))
        return pd.Series({
            "g_stats": len(facts),
            "g_quote": int(bool(re.search(QUOTE, clean))),
            "g_source": int(bool(re.search(SOURCE, clean, re.I))),
            "g_entity_per100": ents / size * 100,
            "g_hotel_per100": hotel / size * 100,
        })
    df = pd.concat([df, df["post_id"].apply(f)], axis=1)
    df["g_answer_first30"] = np.where(df["answer_position"].isna(), np.nan,
                                      (df["answer_position"] <= 0.3).astype(float))
    df["g_answer_heading"] = np.where(df["answer_prominence"].isna(), np.nan,
                                      (df["answer_prominence"] == 2).astype(float))
    df["g_within_year"] = (df["age_days"] <= 365).astype(int)
    return df


# Queries about menus, festivals and discounts (time-sensitive topics)
TIME_SENSITIVE = ["Q01", "Q12", "Q13", "Q22", "Q25"]

# Characters used to flag posts written in traditional Chinese
TRAD = set("們個這來時會說對還樣點過後間開關麼為與經學從現實種東體價錢飯館樓灣號禮歡應讓邊環機際舊歲嗎隻們傳統覺網頁壹貳間廳飲餐廚場")
