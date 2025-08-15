import re
from typing import List

CODE_FENCE_RE = re.compile(r"```([a-zA-Z0-9_+-]*)\n(.*?)```", re.DOTALL)


def extract_code_blocks(text: str) -> List[str]:
    blocks = []

    for m in CODE_FENCE_RE.finditer(text):
        code = m.group(2).strip("\n")

        if code:
            blocks.append(code)

    if not blocks:
        stripped = text.strip()

        if stripped:
            blocks.append(stripped)

    return blocks


def collapse_blocks(blocks: List[str]) -> str:
    if len(blocks) == 1:
        return blocks[0]

    parts = []

    for i, b in enumerate(blocks, 1):
        parts.append(f"# --- Block {i} ---\n{b}")

    return "\n\n".join(parts)
