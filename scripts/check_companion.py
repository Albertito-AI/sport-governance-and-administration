"""Check the teaching indexes, exercise handovers and editable downloads offline."""

import re
from collections import Counter
from pathlib import Path
from urllib.parse import unquote
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile


ROOT = Path(__file__).resolve().parents[1]
OFFICE_PARTS = {".xlsx": "xl/workbook.xml", ".docx": "word/document.xml"}


def check_index(directory, suffixes):
    index = directory / "README.md"
    files = {p.name for p in directory.iterdir()
             if p.is_file() and p != index and p.suffix in suffixes}
    links = []
    for line in index.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith("|"):
            for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", line):
                # Level links are checked against the teaching guide below.
                if target.startswith("../teaching/perspectives.md#case-"):
                    continue
                links.append(unquote(target.partition("#")[0].strip("<>")))
    duplicates = sorted(name for name, count in Counter(links).items() if count > 1)
    missing = sorted(set(links) - files)
    unlisted = sorted(files - set(links))
    if duplicates or missing or unlisted or not files:
        raise ValueError(f"{index.relative_to(ROOT)}: {len(files)} files, "
                         f"broken links {missing}, unlisted files {unlisted}, duplicates {duplicates}")
    return [directory / name for name in sorted(files)]


def check_teaching_material(cases):
    directory = (ROOT / "cases/README.md").read_text(encoding="utf-8")
    landing = (ROOT / "README.md").read_text(encoding="utf-8")
    teaching = ROOT / "teaching"
    notes = (teaching / "facilitator-notes.md").read_text(encoding="utf-8")
    guide = (teaching / "perspectives.md").read_text(encoding="utf-8")
    if f"[{len(cases)} case exercises](cases/README.md)" not in landing:
        raise ValueError("Update the exercise count in README.md")
    if not directory.startswith(f"# {len(cases)} exercises "):
        raise ValueError("Update the exercise count in cases/README.md")
    role_names = ("Administrator", "Coach", "National association", "International federation")
    sections = guide.split('<a name="case-')
    levels = {}
    for block in sections[0].split("## Level ")[1:]:
        for num in re.findall(r"\[(\d+)\]\(#case-\1\)", block):
            if num in levels:
                raise ValueError(f"Duplicate level for case {num}")
            levels[num] = block[0]
    numbers = [f"{i:02d}" for i in range(1, len(cases) + 1)]
    if (sorted(levels) != numbers or set(levels.values()) != set("1234")
            or len(sections) != len(cases) + 1):
        raise ValueError("Each case needs one level and one role section")
    headings = re.findall(r"^## (\d+\. .+)$", notes, re.MULTILINE)
    expected = []
    for number, path in enumerate(cases, 1):
        body = path.read_text(encoding="utf-8")
        title = body.splitlines()[0].removeprefix("# ")
        label = f"{number:02d}. {title}"
        code = f"{number:02d}"
        section = sections[number]
        role_link = f"[Level {levels[code]}](../teaching/perspectives.md#case-{code})"
        if (not section.startswith(f'{code}"></a>')
                or f"[{title}](../cases/{path.name})" not in section
                or any(section.count(f"- **{role}.**") != 1 for role in role_names)
                or not any(role_link in line and f"]({path.name})" in line
                           for line in directory.splitlines())):
            raise ValueError(f"{path.name}: check level and four role prompts")
        expected.append(label)
        if (not path.name.startswith(f"{number:02d}-")
                or f"[{label}]({path.name})" not in directory
                or notes.count(f"[Return to the case](../cases/{path.name})") != 1):
            raise ValueError(f"{path.name}: check number, title and facilitator link")
        if not re.search(r"<details>\s*<summary>.+?</summary>\s*\S.+?</details>",
                         body, re.DOTALL):
            raise ValueError(f"{path.name}: missing change in circumstances")
    if headings != expected:
        raise ValueError("Check the order and titles of the facilitator notes")

    pages = [*cases, ROOT / "cases/README.md", *teaching.glob("*.md")]
    for path in pages:
        for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            target, _, anchor = link.partition("#")
            if target.startswith(("https://", "http://", "mailto:")):
                continue
            destination = path.parent / unquote(target) if target else path
            if not destination.exists():
                raise ValueError(f"{path.name}: missing {link}")
            if anchor.startswith("case-"):
                text = destination.read_text(encoding="utf-8")
                if text.count(f'<a name="{anchor}"></a>') != 1:
                    raise ValueError(f"{path.name}: missing or duplicate section {anchor}")


def check_office_file(path):
    try:
        with ZipFile(path) as package:
            damaged = package.testzip()
            if damaged:
                raise ValueError(f"damaged ZIP member {damaged}")
            for part in ("[Content_Types].xml", OFFICE_PARTS[path.suffix]):
                ElementTree.fromstring(package.read(part))
    except (BadZipFile, KeyError, ValueError, ElementTree.ParseError) as error:
        raise ValueError(f"{path.name}: {error}") from error


if __name__ == "__main__":
    cases = check_index(ROOT / "cases", {".md"})
    check_teaching_material(cases)
    check_office_file(ROOT / "teaching/Decision_Record.docx")
    tools = check_index(ROOT / "tools", OFFICE_PARTS)
    for tool in tools:
        check_office_file(tool)
    print(f"Verified {len(cases)} cases and facilitator sections, "
          f"the decision record and {len(tools)} indexed Office files.")
