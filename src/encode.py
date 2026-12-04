"""Codebook: keyword rules (regular expressions) that turn a post into features.

Used by analysis.ipynb, step 3. feature_values() returns all coded features of one
(query, post) pair; post fields use the recorder's original Chinese names
(标题 title, 正文 body, 作者 author, 点赞数 likes, 图片数量 images)."""

import re
from datetime import date, datetime, timedelta


HOTEL = r"hotel\s*icon|[唯维維]港[荟薈汇匯]"
AMOUNT = r"\d[\d,.]*(?:\s*(?:港币|港幣|港元|HKD|元|蚊|块|塊|折|%))|(?:HK\$|\$|人均|房价|房價)\s*\d[\d,.]*"
CLOCK = r"\d+\s*(?:个?小时|個?小時|分钟|分鐘|點鐘|晚|秒)|(?<!\d)\d{1,2}[:：]\d\d(?!\d)|全天|全日"
DATE = r"\d{1,4}\s*年\s*\d{1,2}\s*月|\d{1,2}月\s*\d{1,2}[日号號]|\d{4}-\d\d-\d\d"
ROOM = r"(?:club|icon)\s*\d{2,3}|(?:全|半|侧|側|正|维港|維港)海景|(?:行政|海景|城景|城市景观|尊贵|豪华|豪華)\s*(?:套房|客房|房型|房间|房間)|(?:双床|雙床|大床|连通|連通)房"
PLACE = r"[0-9一二三四五六七八九十]+\s*楼|[0-9一二三四五六七八九十]+\s*樓|(?<![A-Za-z0-9])\d+F\b|科学馆道|科學館道|(?:站|出口)\s*[A-H]\d?|\d+\s*(?:公里|米|平方米|平米|平方|㎡|m²)"
ASPECTS = {
    "room": r"客房|房间|房間|套房|房型|床|海景|浴缸|浴室|隔音|迷你吧|minibar",
    "dining": r"餐厅|餐廳|早餐|自助餐|菜品|美食|the\s*market|天外天|green|下午茶",
    "facilities": r"泳池|健身|spa|悦椿|悅椿|酒廊|大堂|展厅|展廳|设施|設施",
    "service": r"服务|服務|职员|職員|员工|員工|前台|接待|入住手续|入住手續|清洁|清潔|退房|升级|升級",
    "price": AMOUNT + r"|价格|價格|房费|房費|优惠|優惠|押金|收费|收費|套餐",
    "location": r"交通|地铁|地鐵|港铁|港鐵|步行|尖沙咀|尖东|尖東|红磡|紅磡|科学馆|科學館|星光大道|位置",
}
FIRSTHAND = r"我(?:们|們)?[^。！？\n]{0,14}(?:住了|入住|住过|住過|订了|訂了|去了|试了|試了|选了|選了|吃了|体验|體驗|用过|用過|实测|實測|发现|發現|预订|預訂|点了|點了)|实测|實測|亲测|親測|入住体验|入住體驗|入住记录|入住記錄|这次(?:住|来|來|订|訂|试|試)|上次(?:住|来|來)"
OFFICIAL = r"^\s*(?:[唯維维]港[薈荟匯汇](?:酒店)?\s*(?:hotel\s*icon)?|hotel\s*icon\s*(?:[唯維维]港[薈荟匯汇](?:酒店)?)?)\s*$"
CONDITION = r"(?:仅限|僅限|须持|須持|需凭|需憑|适用|適用|除外|必須|必须|需提前|不适用|不適用|限时|限時|岁以下|歲以下|住客专享|住客專享|每位|每人|另收|额外收费|額外收費)"
LIST = r"^\s*(?:[•●▪◦◆◇✅✔🔹🔸]|[-*]\s+|\d{1,2}[.、．)）]\s*|[一二三四五六七八九十][、．]|[①②③④⑤⑥⑦⑧⑨⑩])"
Q_A = r"faq|q\s*&\s*a|常见问题|常見問題|问答|問答|(?:^|\n)\s*[QA][：:]"
SUMMARY = r"总结|總結|总的来说|總的來說|总体而言|整體來說|结论|結論|一句话总结|一句話總結|评分\s*[：:]|評分\s*[：:]|\d(?:\.\d)?\s*/\s*(?:5|10)\b"
NEG = r"不推荐|不推薦|缺点|缺點|踩雷|失望|不值|太贵|太貴|一般般|隔音差|不太好|不满意|不滿意|遗憾|遺憾|一言难尽|一言難盡|不方便|有点旧|有點舊"
POS = r"推荐|推薦|满意|滿意|不错|不錯|喜欢|喜歡|好吃|舒服|方便|值得|很美|惊喜|驚喜|优秀|優秀|好评|好評"

# Each narrow query has a topic and a stronger textual signal of an answer.
# The display names are never fed into any model.
QUERY_RULES = [
    (r"the market", r"the\s*market|自助", r"榴莲|榴槤|和牛|龙虾|龍蝦|海鲜|海鮮|甜品|刺身|生蚝|生蠔|蟹|榴梿"),
    (r"海景", r"海景|维港景|維港景|港景", ROOM + r"|面向(?:维港|維港|海)|望(?:维港|維港|海)"),
    (r"隔音", r"隔音|噪音|吵|静音|靜音", r"隔音.{0,12}(?:好|差|一般|不错|不錯|强|強)|(?:能|会|會|没|沒|不|听|聽).{0,8}(?:走廊|楼上|樓上|隔壁|噪音)|很安静|很安靜"),
    (r"健身房", r"健身房|健身室|gym|fitness", r"24\s*(?:小[时時]|h)|全天|全日"),
    (r"加床", r"加床|额外床|額外床|折叠床|摺疊床|婴儿床|嬰兒床|extra\s*bed|升级|升級", r"加床|额外床|額外床|extra\s*bed|必须升[级級]|需.{0,5}升[级級]"),
    (r"泳池恒温", r"泳池|游泳池|pool", r"恒[温溫]|恆[温溫]|加[热熱]|暖水|水[温溫]|[温溫]度|\d+度|很冷|不冷|冻|凍"),
    (r"节日布景", r"节日|節日|圣诞|聖誕|布景|布置|佈置|新年|灯饰|燈飾", r"圣诞树|聖誕樹|灯饰|燈飾|装饰|裝飾|布置|佈置|布景|花墙|花牆|打卡"),
    (r"住客.*优惠", r"餐[厅廳]|用餐|餐[饮飲]|住客|自助", r"打折|\d+\s*折|折扣|优惠|優惠|减免|減免|赠送|贈送|专享|專享"),
    (r"polyu.*优惠", r"polyu|理工|港理|港硕|港碩|校友|员工|員工|学生|學生", r"打折|\d+\s*折|折扣|优惠|優惠|免费|免費|专享|專享"),
    (r"附近景点", r"科学馆|科學館|太空馆|太空館|历史博物馆|歷史博物館|星光大道|景点|景點|博物馆|博物館|维港|維港", r"步行|分钟|分鐘|路线|路線|门票|門票|开放|開放|推荐|推薦|可达|可達"),
    (r"附近美食", r"附近|尖沙咀|尖东|尖東|红磡|紅磡|美食|餐厅|餐廳", r"推荐|推薦|必吃|好吃|招牌|人均|港[币幣]"),
    (r"spa", r"spa|悦椿|悅椿|按摩", r"磨砂|推拿|芳疗|芳療|精油|泰式|按摩|护理|護理|手法"),
    (r"交通", r"交通|地[铁鐵]|港[铁鐵]|巴士|步行|打车|打車|的士|[红紅]磡|尖[东東]", r"步行|\d+\s*(?:分钟|分鐘|米)|地铁|地鐵|港铁|港鐵|巴士|的士|站.{0,5}出口|下车|下車|走到"),
    (r"周边攻略", r"周边|周邊|附近|尖沙咀|尖东|尖東|红磡|紅磡|博物馆|博物館|科学馆|科學館|星光大道", r"步行|分钟|分鐘|路线|路線|门票|門票|推荐|推薦|必吃|购物|購物"),
    (r"拍照", r"拍照|拍摄|拍攝|摄影|攝影|打卡|出片|机位|機位", r"泳池|楼|樓|大堂|日落|套房|窗|角度|机位|機位|曝光|绿墙|綠牆"),
    (r"餐厅值得", r"餐厅|餐廳|the\s*market|天外天|green|自助餐|下午茶", r"推荐|推薦|值得|好吃|拿手|招牌|必点|必點|满意|滿意|不错|不錯|最爱|最愛"),
    (r"节日套餐", r"节日|節日|圣诞|聖誕|新年|跨年|除夕|节庆|節慶|中秋|套餐|飨宴|饗宴", r"套餐|菜单|菜單|自助|订座|訂座|预订|預訂|海鲜|海鮮|\d+月|" + AMOUNT),
    (r"设施使用", ASPECTS["facilities"], r"开放|開放|预约|預約|住客|时段|時段|楼|樓|楼层|樓層|\d+F|\d+\s*小时|\d+\s*小時"),
    (r"房间怎么样", ASPECTS["room"], r"体验|體驗|宽敞|寬敞|安静|安靜|舒服|清洁|清潔|隔音|景观|景觀|面积|面積|\d+\s*平|" + ROOM),
]


def has(pattern, text):
    return bool(re.search(pattern, text, re.I))


def posting_date(value, captured_on):
    if isinstance(value, datetime):
        return value.date(), "full_date"
    if isinstance(value, date):
        return value, "full_date"
    value = str(value).strip()
    if re.fullmatch(r"\d{2}-\d{2}", value):
        posted = date.fromisoformat(f"{captured_on.year}-{value}")
        if posted > captured_on:
            posted = posted.replace(year=posted.year - 1)
        return posted, "year_inferred"
    relative = re.fullmatch(r"(\d+)天前", value)
    if relative:
        return captured_on - timedelta(days=int(relative[1])), "relative_to_capture"
    return date.fromisoformat(value[:10]), "full_date"


def feature_values(query, post, age):
    title = post["标题"] or ""
    raw = post["正文"] or ""
    body = re.sub(r"#[^#\n]+(?:\[话题\]|\[話題\])#|#[^#\s]+#", "", raw).strip()
    lines = [line.strip() for line in body.splitlines() if line.strip()]
    segments = re.split(r"[。！？!?；;\n]+", body)
    full = title + "\n" + body
    aspect_flags = {f"topic_{k}": int(has(v, full)) for k, v in ASPECTS.items()}
    aspect_count = sum(aspect_flags.values())
    concrete_patterns = [AMOUNT, ROOM, PLACE, CLOCK, DATE]
    details = {
        re.sub(r"\s+", "", m.group().lower())
        for pattern in concrete_patterns
        for m in re.finditer(pattern, body, re.I)
    }
    lists = sum(has(LIST, line) for line in lines)
    heading_flags = [
        has(LIST, line)
        or (len(line) <= 32 and has(r"[：:]\s*$|[？?]\s*$|^[【「].+[】」]$", line))
        or has(r"^.{2,15}[：:](?!\d)", line)
        for line in lines
    ]
    headings = sum(heading_flags)
    summary = has(SUMMARY, body)
    faq = has(Q_A, full)
    specific = min(3, len(details))
    firsthand = has(FIRSTHAND, body)
    official = has(OFFICIAL, post["作者"] or "")
    repost = has(r"^\s*(?:转发|轉發|转载|轉載)|转自|轉自|搬运自|搬運自|非原创|非原創", body)
    promotion = has(r"诚邀|誠邀|即日起|隆重|重磅登场|重磅登場|欢迎预订|歡迎預訂|限时优惠|限時優惠|官方合作|品牌合作|广告合作|廣告合作", full)
    negative = has(NEG, body)
    positive = has(POS, re.sub(NEG, "", body))
    structure = 3 if headings and summary else 2 if headings else 1 if len(lines) > 1 else 0
    credibility = 0 if repost else 3 if firsthand and specific and negative and positive else 2 if firsthand else 1

    # Mechanical readability proxy, with punctuation/emoji burden treated as reader friction.
    plain = re.sub(r"\[[^\]\n]{1,16}R\]", "", body)
    text_size = len(re.sub(r"\s+", "", plain))
    emoji_markers = len(re.findall(r"\[[^\]\n]{1,16}R\]|[\U0001F300-\U0001FAFF]", body))
    tag_count = len(re.findall(r"#[^#\n]+#", raw))
    burdensome = (emoji_markers + tag_count) >= max(7, text_size / 30)
    long_segments = sum(len(s.strip()) > 100 for s in segments)
    readability = 0 if text_size < 8 else 1 if burdensome or long_segments >= 2 else 2 if long_segments or emoji_markers + tag_count >= 6 else 3

    narrow = next(((topic, answer) for key, topic, answer in QUERY_RULES if has(key, query)), None)
    hotel_title = has(HOTEL, title)
    hotel_full = has(HOTEL, full)
    hotel_early = has(HOTEL, body[:120])
    if narrow:
        topic, answer = narrow
        title_match = has(topic, title)
        topic_present = has(topic, full)
        answer_candidates = [
            i for i, line in enumerate(lines)
            if has(answer, line)
            and (has(topic, line) or (i > 0 and has(topic, lines[i - 1])))
        ]
        answer_lines = [lines[i] for i in answer_candidates]
        direct = any(
            any(has(answer, part) and has(topic, part) for part in re.split(r"[。！？!?；;]+", line))
            for line in answer_lines
        )
        answer_level = 2 if direct else 1 if answer_candidates else 0
        relevance = (3 if title_match and (hotel_full or official) and direct
                     else 2 if answer_candidates else 1 if topic_present or hotel_full or official else 0)
        titled = bool(answer_candidates) and (title_match or any(
            (heading_flags[i] and has(topic, lines[i]))
            or (i > 0 and heading_flags[i - 1] and has(topic, lines[i - 1]))
            for i in answer_candidates
        ))
        stand_alone = any(len(lines[i]) <= 55 for i in answer_candidates) and len(lines) > 1
    else:
        topic = ASPECTS["room"] + "|" + ASPECTS["dining"] + "|" + ASPECTS["facilities"] + "|" + ASPECTS["service"] + "|" + ASPECTS["price"] + "|" + ASPECTS["location"]
        title_match = hotel_title
        answer_candidates = [i for i, line in enumerate(lines) if has(topic, line)]
        answer_lines = [lines[i] for i in answer_candidates]
        answer_level = 2 if (hotel_full or official) and aspect_count >= 2 else 1 if answer_candidates else 0
        relevance = (3 if hotel_title and answer_level == 2
                     else 2 if (hotel_full or official) and answer_candidates
                     else 1 if hotel_full or official or answer_candidates else 0)
        titled = bool(answer_candidates) and any(heading_flags[i] and has(topic, lines[i]) for i in answer_candidates)
        stand_alone = any(len(lines[i]) <= 55 for i in answer_candidates) and len(lines) > 1

    match_text = "\n".join(answer_lines)
    position = None
    if answer_candidates:
        position = sum(len(line) for line in lines[:answer_candidates[0]]) / sum(map(len, lines))
    return {
        "a1_relevance": relevance,
        "a2_specificity": specific,
        "a3_coverage": 3 if aspect_count >= 4 else 2 if aspect_count >= 2 else aspect_count,
        "a4_credibility_proxy": credibility,
        "a5_structure": structure,
        "a6_readability_proxy": readability,
        "likes": post["点赞数"],
        "age_days": age,
        "image_count": post["图片数量"],
        "text_chars": text_size,
        "aspect_count": aspect_count,
        **aspect_flags,
        "title_match": int(title_match),
        "hotel_title": int(hotel_title),
        "hotel_early": int(hotel_early),
        "answer_level": answer_level,
        "answer_position": position,
        "answer_prominence": 2 if titled else 1 if stand_alone else 0 if answer_candidates else None,
        "answer_numeric": int(bool(re.search(r"\d", match_text))),
        "answer_condition": int(has(CONDITION, match_text)),
        "evidence_price": int(has(AMOUNT, body)),
        "evidence_time": int(has(CLOCK + "|" + DATE, body)),
        "evidence_room": int(has(ROOM, body)),
        "evidence_place": int(has(PLACE, body)),
        "evidence_comparison": int(has(r"相比|相较|相較|对比|對比|不同于|不同於|优于|優於|不如|优缺点|優缺點", body)),
        "evidence_steps": int(has(r"步骤|步驟|先.{1,40}再|首先|然后|然後|接着|接著|最后|最後", body)),
        "event_date": int(has(DATE, body)),
        "numbered_lines": lists,
        "heading_lines": headings,
        "paragraph_lines": len(lines),
        "summary_flag": int(summary),
        "faq_flag": int(faq),
        "official_name": int(official),
        "firsthand_markers": int(firsthand),
        "promotion_markers": int(promotion),
        "repost_markers": int(repost),
        "positive_markers": int(positive),
        "negative_markers": int(negative),
        "emoji_count": emoji_markers,
        "hashtag_count": tag_count,
    }
