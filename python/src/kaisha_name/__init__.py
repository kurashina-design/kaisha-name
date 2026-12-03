"""日本の会社名・法人名の正規化と法人格抽出。"""

from dataclasses import dataclass
from importlib.resources import files
from typing import Literal

__all__ = ["Position", "Result", "analyze"]

Position = Literal["prefix", "suffix", "none", "ambiguous"]
_BOUNDARY_SPACE = "\t\n\v\f\r \u3000"


def _parse_rule(line: str) -> tuple[str, str, str]:
    surface, display, *corporate_type = line.split("\t")
    return surface, display, corporate_type[0] if corporate_type else display


_RULES = sorted(
    (_parse_rule(line) for line in
     files(__package__).joinpath("rules.tsv").read_text(encoding="utf-8").splitlines()),
    key=lambda rule: len(rule[0]),
    reverse=True,
)


@dataclass(frozen=True, slots=True)
class Result:
    original: str
    normalized: str
    corporate_type: str | None
    base_name: str
    position: Position


def analyze(original: str) -> Result:
    """法人格を判定し、元の入力と変換結果を返す。"""
    if not isinstance(original, str):
        raise TypeError("Company name must be a string")

    name = original.strip(_BOUNDARY_SPACE)
    prefix = next((rule for rule in _RULES if name.startswith(rule[0])), None)
    if prefix and prefix[0] == name:
        return Result(original, prefix[1], prefix[2], "", "prefix")

    suffix = next((rule for rule in _RULES if name.endswith(rule[0])), None)
    if prefix and suffix:
        return Result(original, name, None, name, "ambiguous")
    if prefix:
        surface, display, corporate_type = prefix
        base_name = name[len(surface):].strip(_BOUNDARY_SPACE)
        return Result(original, display + base_name, corporate_type, base_name, "prefix")
    if suffix:
        surface, display, corporate_type = suffix
        base_name = name[:-len(surface)].strip(_BOUNDARY_SPACE)
        return Result(original, base_name + display, corporate_type, base_name, "suffix")
    return Result(original, name, None, name, "none")
