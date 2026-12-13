"""Parse an Official Journal XHTML act into citable chunks (article, paragraph or point, annex).

Recitals are left out: they explain the act but do not create obligations. Footnote markers are
removed, exponents are kept as ^n. Each chunk has `text` (its own words, used for completeness
checks) and `context` (intro sentence repeated for a split point list).
"""

from __future__ import annotations

import copy
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from lxml import etree

PARA_ID = re.compile(r"^\d{3}\.\d{3}$")
ART_ID = re.compile(r"^art_(\d+[a-z]?)$")


@dataclass
class Chunk:
    id: str
    act: str
    article: str  # article number, or "annex III"
    part: str  # paragraph/point label, "" for a whole article
    title: str
    chapter: str
    text: str
    context: str = ""

    def as_dict(self) -> dict:
        return asdict(self)


def local(e) -> str:
    return etree.QName(e).localname if isinstance(e.tag, str) else ""


def cls(e) -> str:
    return e.get("class") or ""


def normalise(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("\xa0", " ")).strip()


def clean(root) -> None:
    """Drop footnote markers (keeping the text after them) and mark exponents, in place."""
    for a in list(root.iter("{*}a")):
        sup = [c for c in a if cls(c).startswith("oj-super")]
        if sup and (a.get("href") or "").startswith("#ntr"):
            parent, tail = a.getparent(), a.tail or ""
            prev = a.getprevious()
            # the marker is written as "(<a>..</a>)" or "<a>(..)</a>"; strip stray brackets
            if tail.startswith(")"):
                tail = tail[1:]
            if prev is not None:
                prev.tail = (prev.tail or "").removesuffix("(") + tail
            else:
                parent.text = (parent.text or "").removesuffix("(") + tail
            parent.remove(a)
    for s in root.iter("{*}span"):
        if cls(s) == "oj-super" and re.fullmatch(r"\d+", (s.text or "").strip()):
            s.text = "^" + s.text.strip()


def block_text(node) -> str:
    """Text of a node, one space between paragraph-level blocks, inline markup joined."""
    pieces = []

    def walk(e):
        if local(e) == "p":
            pieces.append("".join(e.itertext()))
        else:
            if e.text and e.text.strip():
                pieces.append(e.text)
            for c in e:
                walk(c)
                if c.tail and c.tail.strip():
                    pieces.append(c.tail)

    walk(node)
    return normalise(" ".join(pieces))


def chapter_of(node) -> str:
    for a in node.iterancestors():
        if (a.get("id") or "").startswith("cpt_"):
            t = a.xpath('.//*[@class="oj-ti-section-2"]')
            return block_text(t[0]) if t else ""
    return ""


def article_chunks(node, act: str, split_over: int) -> list[Chunk]:
    number = ART_ID.match(node.get("id")).group(1)
    titles = node.xpath('./*[@class="eli-title"]')
    title = block_text(titles[0]) if titles else ""
    body = [c for c in node if cls(c) not in ("oj-ti-art", "eli-title") and local(c)]
    common = {"act": act, "article": number, "title": title, "chapter": chapter_of(node)}
    paras = [c for c in body if PARA_ID.match(c.get("id") or "")]

    def make(part, elements, context=""):
        text = normalise(" ".join(block_text(e) for e in elements))
        suffix = f":{part}" if part else ""
        return Chunk(id=f"{act}:{number}{suffix}", part=part, text=text, context=context, **common)

    if paras:
        out, loose = [], [c for c in body if c not in paras]
        if loose:
            out.append(make("intro", loose))
        out += [make(str(int(p.get("id").split(".")[1])), [p]) for p in paras]
    else:
        tables = [c for c in body if local(c) == "table"]
        whole = normalise(" ".join(block_text(e) for e in body))
        if len(whole) > split_over and len(tables) > 1:
            intro = [c for c in body if c not in tables]
            context = normalise(" ".join(block_text(e) for e in intro))
            out = []
            for i, t in enumerate(tables, 1):
                label = block_text(t).split(" ", 1)[0].strip("()") or str(i)
                out.append(make(label, [t], context))
        else:
            out = [make("", body)]
    return [c for c in out if c.text]


def annex_chunks(node, act: str, piece_chars: int) -> list[Chunk]:
    roman = node.get("id").split("_", 1)[1]
    heads = [c for c in node if cls(c) == "oj-doc-ti"]
    title = block_text(heads[1]) if len(heads) > 1 else ""
    body = [c for c in node if c not in heads and local(c)]
    pieces, cur, size = [], [], 0
    units = []
    for e in body:
        if local(e) == "table" and len(block_text(e)) > piece_chars:
            units += e.xpath(
                './*[local-name()="tbody"]/*[local-name()="tr"]|./*[local-name()="tr"]'
            )
        else:
            units.append(e)
    for e in units:
        t = block_text(e)
        if cur and size + len(t) > piece_chars:
            pieces.append(cur)
            cur, size = [], 0
        cur.append(t)
        size += len(t)
    if cur:
        pieces.append(cur)
    return [
        Chunk(
            id=f"{act}:annex {roman}:{i}",
            act=act,
            article=f"annex {roman}",
            part=str(i),
            title=title,
            chapter="Annexes",
            text=normalise(" ".join(p)),
        )
        for i, p in enumerate(pieces, 1)
    ]


def load_tree(path: Path):
    tree = etree.parse(str(path))
    clean(tree.getroot())
    return tree


def parse_act(path: Path, act: str, split_over: int = 1500, piece_chars: int = 1500) -> list[Chunk]:
    root = load_tree(path).getroot()
    out = []
    for node in root.iter("{*}div"):
        ident = node.get("id") or ""
        if ART_ID.match(ident):
            out += article_chunks(node, act, split_over)
        elif re.fullmatch(r"anx_[IVXL]+", ident):
            out += annex_chunks(node, act, piece_chars)
    return out


def completeness(path: Path, chunks: list[Chunk]) -> list[str]:
    """Articles whose chunk texts do not add up to the article body (whitespace ignored)."""
    root = load_tree(path).getroot()
    squash = lambda s: re.sub(r"\s", "", s)  # noqa: E731
    got: dict[str, str] = {}
    for c in chunks:
        if c.article not in got:
            got[c.article] = squash(c.context)
        got[c.article] += squash(c.text)
    bad = []
    for node in root.iter("{*}div"):
        ident = node.get("id") or ""
        m = ART_ID.match(ident)
        if m:
            key, skipped = m.group(1), ("oj-ti-art", "eli-title")
        elif re.fullmatch(r"anx_[IVXL]+", ident):
            key, skipped = f"annex {ident.split('_', 1)[1]}", ("oj-doc-ti",)
        else:
            continue
        body = copy.deepcopy(node)
        for c in [c for c in body if cls(c) in skipped]:
            body.remove(c)
        want = squash("".join(body.itertext()))
        if sorted(want) != sorted(got.get(key, "")):
            bad.append(key)
    return bad


def cross_references(chunk: Chunk, numbers: dict[str, str]) -> list[tuple[str, str]]:
    """(target act, article) pairs cited in a chunk. 'external' = an act outside the corpus."""
    by_number = {v: k for k, v in numbers.items()}
    refs = []
    for m in re.finditer(
        r"Articles? (\d+[a-z]?)(?:\(\d+\))*(?:,? points? \([a-z0-9]+\))?"
        r"( of (?:Regulation|Directive) (?:\((?:EU|EC|EEC)\) )?(?:No )?(\d+/\d+)(?:/E[CU])?)?",
        chunk.text,
    ):
        after = chunk.text[m.end() :]
        if m.group(2):
            target = by_number.get(m.group(3), "external")
        elif re.match(
            r"(?:\(\d+\))* (?:TFEU|TEU|of th(?:e|at) (?!Regulation\b|Directive\b)|of that )", after
        ):
            target = "external"
        elif chunk.title.startswith("Amendment") and " to " in chunk.title:
            target = "external"
        else:
            target = chunk.act
        refs.append((target, m.group(1)))
    return refs
