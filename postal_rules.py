"""Build-time rules shared by update.py and the nationwide audit."""
import re
from itertools import groupby
from operator import itemgetter


def normalize_town(code, pref, city, town, office):
    # Categories are mutually exclusive in this order.
    if not town:
        return "事業所・空欄" if office else "要確認", ""
    if town == "以下に掲載がない場合":
        return "該当町域なしの案内", ""
    if "の次に" in town and "場合" in town:
        if city.endswith(town.split("の次に")[0]):
            return "自治体直後の番地", ""
        if (code, city, town) == ("8572427", "西海市", "大島町の次に番地がくる場合"):
            return "西海市大島町", "大島町"
        return "要確認", ""
    if town.endswith("一円"):
        if town == "一円":
            return "地名の一円", town
        if city.endswith(town[:-2]) and town[:-2].endswith(("市", "町", "村")):
            return "自治体一円", ""
        return "要確認", ""
    base = town.split("（")[0]
    if re.search("[、〜～]", base):
        if city == "和賀郡西和賀町":
            m = re.fullmatch(r"(.+?)[０-９]+地割[、〜～]\1[０-９]+地割", base)
            if m:
                return "地割・同名反復", m[1]
        if city == "九戸郡洋野町" and re.fullmatch("種市第[０-９]+地割[〜～]第[０-９]+地割", base):
            return "地割・種市", "種市"
        if base == "甲、乙" and city == "小豆郡土庄町":
            return "甲乙の選択", ""
        if base == "井道、奥井道、内井道" and city == "新城市":
            return "異なる地名の列挙", ""
        return "要確認", ""
    if re.search("場合|の次に|以下に掲載|その他|階層不明|を除く|[()「」]", base):
        return "要確認", ""
    if "（" not in town and "）" not in town:
        return ("事業所・町域あり" if office else "通常表記"), town
    m = re.fullmatch(r"([^（）]+)(（高層棟）)?（([^（）]+)）", town)
    if not m:
        return "要確認", ""
    name, wing, detail = m.groups()
    if re.fullmatch("[０-９]+階", detail):
        return "特定階", name + (wing or "") + detail
    if detail == "地階・階層不明":
        return "階層不明", name + (wing or "")
    if wing:
        return "要確認", ""
    if detail == "その他":
        return "その他", name
    if city.startswith("京都市") and re.search("通|上る|下る|東入|西入", detail):
        return "京都の通り・方向", name
    if re.search("除く|以外|含む|その他|「", detail):
        return "除外・包含など", name
    if re.fullmatch("[０-９、〜～]+丁目|丁目", detail):
        return "丁目条件", name
    if re.search("[０-９]|番地|地割", detail):
        return "番地・数字等", name
    if "、" in detail:
        return "括弧内列挙", name
    return "括弧内その他の語", name


# One entry can list several town names, such as 井道、奥井道、内井道.
SEVERAL_TOWNS = ("甲乙の選択", "異なる地名の列挙")


def common(rows):
    result = []
    for col in zip(*rows):
        if not col[0] or len(set(col)) > 1:
            break
        result.append(col[0])
    return result


def encode_rows(rows):
    """Store only deviations from the first raw address, on its row."""
    for code, group in groupby(sorted(rows), key=itemgetter(0)):
        candidates = list(group)
        values = []
        listed = False
        for row in candidates:
            kind, town = normalize_town(*row[:4], len(row) == 6)
            if kind == "要確認":
                raise ValueError(f"Unknown town format: {code} {row[3]}")
            listed |= kind in SEVERAL_TOWNS
            values.append((row[1], row[2], town))
        fields = common(values)
        first = candidates[0]
        # 0 = several prefectures, 1 = several cities, 2 = no town in the data,
        # 3 = replacement town, 4 = several towns.
        tag = str(len(fields)) + (fields[2] if len(fields) == 3 else "")
        if len(fields) == 2 and (listed or len({town for _, _, town in values}) > 1):
            tag = "4"
        # Without a tag, the first row is the result, and an empty town means 2.
        if tag == "4" or fields + [""] * (3 - len(fields)) != list(first[1:4]):
            first += (tag,)
        yield first
        yield from candidates[1:]
