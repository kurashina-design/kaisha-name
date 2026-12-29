"""日本の会社名・法人名の正規化と法人格抽出。"""

from dataclasses import dataclass
from importlib.resources import files
from typing import Literal
import unicodedata

__all__ = ["Position", "Result", "analyze"]

Position = Literal["prefix", "suffix", "middle", "none", "ambiguous"]
_BOUNDARY_SPACE = "\t\n\v\f\r \u3000"
_REMOVE_SPACE = str.maketrans("", "", _BOUNDARY_SPACE)
_BRANCH_ENDINGS = (
    "支店", "営業所", "出張所", "支所", "支社", "事業部", "事業本部", "物流センター",
    "営業部", "企画部", "総務部", "管理部", "販売部", "製造部", "工事部", "開発部", "経営企画室",
)


def _parse_rule(line: str) -> list[tuple[str, str, str]]:
    surface, display, *rest = line.split("\t")
    corporate_type = rest[0] if rest else display
    if len(surface) > 2 and surface[0] == "（" and surface[-1] == "）":
        # 全角括弧の表記は、半角括弧や全角・半角の混在にも一致させる。
        return [(opening + surface[1:-1] + closing, display, corporate_type)
                for opening in "（(" for closing in "）)"]
    return [(surface, display, corporate_type)]


_RULES = sorted(
    (rule for line in
     files(__package__).joinpath("rules.tsv").read_text(encoding="utf-8").splitlines()
     for rule in _parse_rule(line)),
    key=lambda rule: len(rule[0]),
    reverse=True,
)


# 商号の中で単語の区切りに空白を使えるのは、ローマ字の単語の間だけ（法務省の案内）。
_ROMAJI_SYMBOLS = "&'’,-‐.・＆＇，－．･"


def _is_romaji(char: str) -> bool:
    return ("A" <= char <= "Z" or "a" <= char <= "z" or "0" <= char <= "9"
            or "Ａ" <= char <= "Ｚ" or "ａ" <= char <= "ｚ" or "０" <= char <= "９"
            or char in _ROMAJI_SYMBOLS)


def _split_trailing(body: str) -> tuple[str, str | None]:
    """前株の法人格に続く部分を、ローマ字の単語の間ではない最初の空白で分ける。"""
    index = 0
    while index < len(body):
        if body[index] not in _BOUNDARY_SPACE:
            index += 1
            continue
        end = index
        while end < len(body) and body[end] in _BOUNDARY_SPACE:
            end += 1
        if not (_is_romaji(body[index - 1]) and _is_romaji(body[end])):
            return body[:index], body[end:]
        index = end
    return body, None


def _find_inner(name: str) -> list[tuple[int, tuple[str, str, str]]]:
    """名前の途中にある法人格を、左から最長一致で重ならないように探す。"""
    found = []
    index = 0
    while index < len(name):
        rule = next((rule for rule in _RULES if name.startswith(rule[0], index)), None)
        if rule:
            found.append((index, rule))
            index += len(rule[0])
        else:
            index += 1
    return found


@dataclass(frozen=True, slots=True)
class Result:
    original: str
    normalized: str
    corporate_type: str | None
    base_name: str
    trailing: str | None
    position: Position


def _analyze_rules(original: str) -> Result:
    """法人格を判定し、元の入力と変換結果を返す。"""
    if not isinstance(original, str):
        raise TypeError("Company name must be a string")

    name = original.strip(_BOUNDARY_SPACE)
    prefix = next((rule for rule in _RULES if name.startswith(rule[0])), None)
    if prefix and prefix[0] == name:
        return Result(original, prefix[1], prefix[2], "", None, "prefix")

    suffix = next((rule for rule in _RULES if name.endswith(rule[0])), None)
    if prefix and suffix:
        return Result(original, name, None, name, None, "ambiguous")
    if prefix:
        surface, display, corporate_type = prefix
        body = name[len(surface):].lstrip(_BOUNDARY_SPACE)
        base_name, trailing = _split_trailing(body)
        position = ("ambiguous" if trailing is None and base_name.endswith(_BRANCH_ENDINGS)
                    and base_name not in _BRANCH_ENDINGS else "prefix")
        return Result(original, display + body, corporate_type, base_name, trailing, position)
    if suffix:
        surface, display, corporate_type = suffix
        base_name = name[:-len(surface)].rstrip(_BOUNDARY_SPACE)
        return Result(original, base_name + display, corporate_type, base_name, None, "suffix")

    inner = _find_inner(name)
    if len(inner) == 1:
        index, (surface, display, corporate_type) = inner[0]
        base_name = name[:index].rstrip(_BOUNDARY_SPACE)
        rest = name[index + len(surface):]
        return Result(original, base_name + display + rest, corporate_type, base_name,
                      rest.lstrip(_BOUNDARY_SPACE), "suffix")
    if inner:
        return Result(original, name, None, name, None, "ambiguous")
    return Result(original, name, None, name, None, "none")


def _registered_key(value: str) -> str:
    """登記名の照合用のキー。全角・半角などの互換文字と空白の違いを除く。"""
    return unicodedata.normalize("NFKC", value).translate(_REMOVE_SPACE)


def _load_registered():
    registered = {}
    for line in files(__package__).joinpath("registered.tsv").read_text(encoding="utf-8").split("\n"):
        if not line:
            continue
        name, corporate_type, position, base = line.split("\t")
        key = _registered_key(name)
        registered[key] = corporate_type, position, len(key) - len(_registered_key(base))
    return registered


_REGISTERED = _load_registered()


def analyze(original: str) -> Result:
    """法人格を判定し、登記名の例外を適用する。"""
    result = _analyze_rules(original)
    name = result.normalized
    for end in range(len(name), -1, -1):
        if end != len(name) and name[end] not in _BOUNDARY_SPACE:
            continue
        match = _REGISTERED.get(_registered_key(name[:end]))
        if match is None:
            continue
        corporate_type, position, width = match
        body, trailing = name[:end], name[end:].lstrip(_BOUNDARY_SPACE)
        if position != "middle":
            step = 1 if position == "prefix" else -1
            index = 0 if step == 1 else len(body) - 1
            while width > 0:
                width -= len(_registered_key(body[index]))
                index += step
            body = (body[index:].lstrip(_BOUNDARY_SPACE) if step == 1
                    else body[:index + 1].rstrip(_BOUNDARY_SPACE))
        return Result(original, name, corporate_type, body.rstrip(_BOUNDARY_SPACE),
                      trailing or None, position)
    return result
