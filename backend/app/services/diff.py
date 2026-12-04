"""Real line diff between the original and customized resume text.

Uses difflib.SequenceMatcher (standard library, no new dependency).
Each opcode becomes a ChangeItem:
- "replace" -> modified, showing the new line(s)
- "insert"  -> added
- "delete"  -> removed
The section is inferred from the nearest preceding ALL-CAPS heading
line in the customized text, so changes are grouped under Summary,
Skills, Experience, etc. instead of a generic label.
"""
import difflib
import re

from ..schemas import ChangeItem

_HEADING_RE = re.compile(r"^[A-Z][A-Z /&]{2,}$")
_MAX_CHANGES = 12


def _section_for(lines: list[str], index: int) -> str:
    section = "resume"
    for line in lines[: index + 1]:
        if _HEADING_RE.match(line.strip()):
            section = line.strip().title()
    return section


def compute_changes(original_text: str, customized_text: str) -> list[ChangeItem]:
    orig = [line.strip() for line in original_text.splitlines() if line.strip()]
    new = [line.strip() for line in customized_text.splitlines() if line.strip()]
    matcher = difflib.SequenceMatcher(a=orig, b=new, autojunk=False)
    changes: list[ChangeItem] = []
    for tag, _i1, _i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        for line in new[j1:j2]:
            if len(changes) >= _MAX_CHANGES:
                return changes
            change_type = {"replace": "modified", "insert": "added", "delete": "removed"}[tag]
            changes.append(
                ChangeItem(
                    section=_section_for(new, j1),
                    change_type=change_type,
                    text=line[:200],
                )
            )
        if tag == "delete":
            for line in orig[_i1:_i2]:
                if len(changes) >= _MAX_CHANGES:
                    return changes
                changes.append(
                    ChangeItem(section=_section_for(new, j1), change_type="removed", text=line[:200])
                )
    return changes
