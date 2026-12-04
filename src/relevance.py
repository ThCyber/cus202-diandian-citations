"""Rule for "relevant but uncited" (query, post) pairs (analysis.ipynb, step 2)."""

import encode

EXTRA = [
    # stay-type broad queries: the post must talk about the room / the stay
    (r"值不值得住|入住评价|住宿经历", r"客房|房间|房間|套房|房型|入住|住了|住过|住過|酒店体验|staycation"),
    (r"节日布景", r"圣诞|聖誕|节日|節日|新年|春节|春節|中秋|万圣|萬聖|情人节|情人節"),
    (r"住客.*优惠", r"住客|房客|入住|酒店客人"),
    (r"附近美食", r"附近|周边|周邊|楼下|樓下|对面|對面|隔壁|步行|走路"),
    (r"房间怎么样", r"客房|房间|房間|房型|入住|住了|住过|住過"),
]

def is_relevant(feat, post, query):
    """Uncited pair counts only if the post is about Hotel ICON and the text
    gives at least a partial answer to the query (codebook A1 >= 2), plus
    the query's extra condition, if any."""
    full = (post["标题"] or "") + "\n" + (post["正文"] or "")
    # multi-hotel / multi-restaurant round-ups ("住这5家新酒店", "酒店合集"):
    # the matched words usually describe another venue, not Hotel ICON
    if encode.has(r"[0-9一二三四五六七八九十]+\s*家|合集", post["标题"] or ""):
        return False
    if not (feat["a1_relevance"] >= 2 and (encode.has(encode.HOTEL, full) or feat["official_name"])):
        return False
    return all(encode.has(need, full) for key, need in EXTRA if encode.has(key, query))
