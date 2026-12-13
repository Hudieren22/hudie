"""练习一：对照标签清洗需求，找出旧实现漏掉的情况。"""

SAMPLE = ["  AI ", "ai", "Git", " ", "git", "中文", "中文"]


def original(tags: list[str]) -> list[str]:
    """保留有缺陷的旧实现，供复现和对照。"""
    return list(dict.fromkeys(tags))


def normalize_tags(tags: list[str]) -> list[str]:
    """去首尾空白、忽略空标签，按首次出现的顺序和拼写去重。"""
    result = []
    seen = set()
    for raw in tags:
        tag = raw.strip()
        key = tag.casefold()
        if tag and key not in seen:
            seen.add(key)
            result.append(tag)
    return result


if __name__ == "__main__":
    print("输入  ", SAMPLE)
    print("旧实现", original(SAMPLE))
    print("参考解", normalize_tags(SAMPLE))
