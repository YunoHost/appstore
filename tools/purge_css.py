#!/usr/bin/env python3
"""Strip rules from the built tailwind.css whose classes no template uses (nightwind's dead dark-mode bulk)."""
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
css_path = root / "assets" / "tailwind.css"
content = "\n".join(p.read_text() for p in (root / "templates").glob("*.html"))

# token charset spans jinja quoting and tailwind arbitrary values like `text-[10px]`
used = set(re.findall(r"[A-Za-z0-9_:./%\[\]()#,-]+", content))

# Classes composed at runtime from data, cf. the safelist of tailwind.config.js
dynamic = [re.compile(r"^text-[a-z]+-\d+$"), re.compile(r"^border-[a-z]+-\d+$")]


def class_is_used(name):
    name = name.replace("\\", "")  # .hover\:text-blue-400 -> hover:text-blue-400
    return name in used or any(p.match(name) for p in dynamic)


def rule_is_used(selector):
    # a multi-class selector (.dark .bg-gray-800) is dead if any class is unused
    classes = re.findall(r"\.((?:\\.|[A-Za-z0-9_-])+)", selector)
    return all(class_is_used(c) for c in classes) if classes else True


def purge(css):
    # leaf rules only; empty @media/@keyframes wrappers left behind are valid
    return re.sub(
        r"[^{};@]*?\{[^{}]*\}",
        lambda m: m.group(0) if rule_is_used(m.group(0).split("{")[0]) else "",
        css,
    )


def main():
    css = css_path.read_text()
    purged = purge(css)
    if purged.count("{") < css.count("{") // 100:
        sys.exit("purge removed (almost) everything, aborting")
    css_path.write_text(purged)
    print(
        f"{css_path.name}: {len(css)} -> {len(purged)} bytes "
        f"({len(purged) * 100 // len(css)}% of original kept)"
    )


if __name__ == "__main__":
    main()
