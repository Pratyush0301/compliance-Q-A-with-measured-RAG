import pytest

from crag.corpus import Chunk, completeness, cross_references, parse_act

XHTML = """<?xml version="1.0" encoding="UTF-8"?>
<html xmlns="http://www.w3.org/1999/xhtml"><body>
<div id="cpt_I"><p class="oj-ti-section-1">CHAPTER I</p>
 <div class="eli-title"><p class="oj-ti-section-2">General provisions</p></div>
 <div id="art_1"><p class="oj-ti-art">Article 1</p>
  <div class="eli-title"><p class="oj-sti-art">Scope</p></div>
  <div id="001.001"><p class="oj-normal">1. Compute above 10<span class="oj-super">25</span> counts
   <a href="#ntr1">(<span class="oj-super oj-note-tag">1</span>)</a>.</p></div>
  <div id="001.002"><p class="oj-normal">2. See Article 2 and Article 16 TFEU.</p></div>
 </div>
 <div id="art_2"><p class="oj-ti-art">Article 2</p>
  <div class="eli-title"><p class="oj-sti-art">Definitions</p></div>
  <p class="oj-normal">The following definitions apply:</p>
  <table><tr><td><p>(1)</p></td><td><p>'alpha' means {filler};</p></td></tr></table>
  <table><tr><td><p>(2)</p></td><td><p>'beta' means {filler}.</p></td></tr></table>
 </div>
</div>
<div id="anx_I"><p class="oj-doc-ti">ANNEX I</p><p class="oj-doc-ti">Sectors</p>
 <p class="oj-normal">Energy and transport.</p></div>
</body></html>""".replace("{filler}", "something " * 20)


@pytest.fixture
def act(tmp_path):
    p = tmp_path / "act.xhtml"
    p.write_text(XHTML, encoding="utf-8")
    return p, parse_act(p, "X", split_over=100)


def test_paragraphs_points_and_annex_become_chunks(act):
    _, chunks = act
    assert [c.id for c in chunks] == ["X:1:1", "X:1:2", "X:2:1", "X:2:2", "X:annex I:1"]
    assert chunks[2].context == "The following definitions apply:"
    assert chunks[0].title == "Scope" and chunks[0].chapter == "General provisions"


def test_footnote_markers_removed_and_exponents_kept(act):
    _, chunks = act
    assert chunks[0].text == "1. Compute above 10^25 counts ."


def test_completeness_passes_and_detects_loss(act):
    path, chunks = act
    assert completeness(path, chunks) == []
    assert completeness(path, chunks[1:]) == ["1"]


def test_cross_references_separate_treaty_and_other_acts():
    numbers = {"X": "2000/1", "Y": "2016/679"}
    c = Chunk(
        "X:1",
        "X",
        "1",
        "",
        "t",
        "",
        "See Article 2, Article 16 TFEU and Article 9 of "
        "Regulation (EU) 2016/679 and Article 5 of Directive (EU) 2015/1.",
    )
    assert cross_references(c, numbers) == [
        ("X", "2"),
        ("external", "16"),
        ("Y", "9"),
        ("external", "5"),
    ]
