"""기출 분석 덱(16:9, 사이드 레일 + 그림 삽입형)을 PNG 로 낸다.

쓰기:  python deck_build.py <exam.json> <deck.json> <출력폴더>
       python deck_build.py --selftest      (양성 대조: 넘치는 장과 빠진 그림을 정말 잡는지)

exam.json 은 ver1·ver2 가 쓰는 그 파일이다. deck.json 꼴은 references/deck-json.md.
넘치는 장이나 안 뜨는 그림이 하나라도 있으면 exit 1 이다. 「적중」 이라는 말은
등급 A(같은 문장)인 대조 장에만 이 빌더가 붙인다. deck.json 에서 제목을 따로 적지 않는다.
"""
import html
import io
import json
import math
import os
import sys
import tempfile

from PIL import Image
from playwright.sync_api import sync_playwright

W, H = 1600, 900
ROWS = 10  # 표 한 장에 들어가는 문항 수 (소계 줄과 알림 상자가 함께 들어간다)
INK4 = ["#b26a00", "#2f66d0", "#6b3fc4", "#0f8a5f"]  # 표의 유형 글자색
GRADES = {"A": "같은 문장", "B": "같은 지문 · 대화", "C": "같은 문법 · 물음 꼴"}
HEAD = {"A": "적중", "B": "같은 지문", "C": "같은 물음 꼴"}
VERDICTS = ("원전", "변형", "새로 쓴 글", "미확인")  # references/source-probe.md §3
THEMES = {  # 띠, 선, 글자, 강조, 옅은 면, 막대, 짙은 면, 짙은 면 위 글자
    "yellow": ("#fff8dc", "#ead9a0", "#3d2f00", "#d18f00", "#fff1b8", "#e0a800", "#ffc905", "#222"),
    "navy": ("#eef2f8", "#c9d3e6", "#14233f", "#2f5fb3", "#dfe8f7", "#4a78c8", "#2f5fb3", "#fff"),
    "mint": ("#eaf6f0", "#bfe0d0", "#12382b", "#1f9d73", "#d8f0e5", "#35b58a", "#1f9d73", "#fff"),
}
esc = html.escape
HERE = os.path.dirname(os.path.abspath(__file__))


def stop(msg):
    sys.exit("멈춤: " + msg)


def agg(items, key):
    box = {}
    for it in items:
        cell = box.setdefault(it[key], [0, 0])
        cell[0] += it["points"]
        cell[1] += 1
    return sorted(box.items(), key=lambda kv: -kv[1][0])


def check(deck, base):
    """deck.json 을 지면에 올리기 전에 막는다."""
    labels = {}
    for h in deck.get("hits", []):
        if h.get("grade") not in GRADES:
            stop("hits 의 등급은 A·B·C 뿐입니다: %s" % h)
        if not h.get("ours") or not h.get("what"):
            stop("hits 에 우리 자료 자리(ours)와 실제 출제(what)가 비었습니다: %s" % h.get("exam"))
        labels[h["exam"]] = h["grade"]
    for c in deck.get("compares", []):
        if c.get("chapter", "hit") == "hit" and labels.get(c["exam"]) != c.get("grade"):
            stop("대조 장 「%s」 가 hits 표에 없거나 등급이 다릅니다. 등급은 hits 한 곳에서만 정합니다" % c["exam"])
        if not c.get("note"):
            stop("대조 장 「%s」 에 무엇이 같고 무엇이 다른지(note)가 비었습니다" % c["exam"])
        for src, _ in c["ours"] + c["real"]:
            if not os.path.isfile(os.path.join(base, src)):
                stop("그림이 없습니다: %s" % src)
    outside = deck.get("outside")
    if outside:
        if not outside.get("note"):
            stop("outside.note(무엇과 맞대어 범위 밖이라고 했는지)가 비었습니다")
        for r in outside.get("rows", []):
            if r.get("verdict") not in VERDICTS:
                stop("outside 의 판정은 %s 뿐입니다: %s" % (" · ".join(VERDICTS), r.get("exam")))
            if r["verdict"] in ("원전", "변형") and not r.get("source"):
                stop("outside 「%s」 판정이 %s 인데 출처(source)가 비었습니다" % (r.get("exam"), r["verdict"]))
            if r.get("img") and not os.path.isfile(os.path.join(base, r["img"])):
                stop("그림이 없습니다: %s" % r["img"])
    if deck.get("hits") and not deck.get("hit_sources"):
        stop("hit_sources(무엇과 대조했는지, 자료 제작일과 시험일)가 비었습니다")


def hbars(pairs):
    top = max(v for _, v in pairs)
    return '<div class="hb">%s</div>' % "".join(
        '<div><b>%s</b><span><i style="width:%d%%"></i></span><em>%g점</em></div>' % (esc(n), int(v / top * 100), v)
        for n, v in pairs)


def radar(pairs):
    """큼직한 레이다. 축 이름과 점수를 꼭짓점 바깥에 적는다."""
    n, c, r = len(pairs), 330, 250
    top = max(v for _, v in pairs)
    at = lambda i, f: (c + r * f * math.cos(math.radians(-90 + 360 * i / n)),  # noqa: E731
                       c + r * f * math.sin(math.radians(-90 + 360 * i / n)))
    poly = lambda f: " ".join("%.1f,%.1f" % at(i, f(i)) for i in range(n))  # noqa: E731
    out = "".join('<polygon points="%s" fill="%s" stroke="var(--line)" stroke-width="2"/>' % (poly(lambda _: f), fill)
                  for f, fill in ((1, "var(--soft)"), (0.66, "#fff"), (0.33, "var(--soft)")))
    out += "".join('<line x1="%d" y1="%d" x2="%.1f" y2="%.1f" stroke="var(--line)" stroke-width="1.5"/>' % ((c, c) + at(i, 1)) for i in range(n))
    out += '<polygon points="%s" fill="var(--bar)" fill-opacity=".55" stroke="var(--ink)" stroke-width="3"/>' % poly(lambda i: pairs[i][1] / top)
    for i, (name, v) in enumerate(pairs):
        x, y = at(i, 1.0)
        out += '<circle cx="%.1f" cy="%.1f" r="6" fill="var(--ink)"/>' % at(i, v / top)
        lx, ly = at(i, 1.15)
        anchor = "middle" if abs(lx - c) < 40 else ("start" if lx > c else "end")
        lx = lx - 26 if anchor == "start" else (lx + 26 if anchor == "end" else lx)
        out += ('<text x="%.1f" y="%.1f" text-anchor="%s" font-size="27" font-weight="800" fill="var(--ink)">%s</text>'
                '<text x="%.1f" y="%.1f" text-anchor="%s" font-size="24" font-weight="700" fill="var(--accent)">%g점</text>' % (
                    lx, ly, anchor, esc(name[:9]), lx, ly + 30, anchor, v))
    return '<svg viewBox="-95 25 850 640">%s</svg>' % out


def table(items, label, top):
    kinds = []
    for it in items:
        if it["type"] not in kinds:
            kinds.append(it["type"])
    rows = ""
    for it in items:
        cls = "kill" if it["difficulty"] == "상" else ("top" if it["points"] == top else "")
        rows += "<tr class='%s'><td>%s</td><td>%g점</td><td style='color:%s'><b>%s</b></td><td>%s</td><td>%s</td><td class='l'>%s</td></tr>" % (
            cls, label(it), it["points"], INK4[kinds.index(it["type"]) % 4], esc(it["type"]), esc(it["source"]), it["difficulty"],
            esc(it.get("basis", "").split(":", 1)[-1].split(" — ")[0][:34]))
    rows += "<tr class='sum'><td>소계</td><td>%g점</td><td colspan='4'>%s ~ %s 합계</td></tr>" % (
        sum(i["points"] for i in items), label(items[0]), label(items[-1]))
    return ("<table><thead><tr><th>문항</th><th>배점</th><th>유형</th><th>출처</th><th>난이도</th><th>본 것</th></tr></thead>"
            "<tbody>%s</tbody></table>" % rows)


def pages(exam, deck, base):
    items = exam["items"]
    meta = exam["meta"]
    written = [i for i in items if i["type"] == "서술형"]
    choice = [i for i in items if i["type"] != "서술형"]
    first_written = min([i["no"] for i in written], default=0)
    src = agg(items, "source")
    hits = deck.get("hits", [])
    nav = ["시험 범위", "출제 경향", "문항별 분석"] + (["우리 자료 대조"] if hits else []) + ["등급을 가른 문항", "다음 학습"]
    brand = deck.get("brand") or exam["brand"]["academy"]
    where = "%s %s · %s %s" % (meta["school"], meta.get("grade_label", ""), meta["term"], meta["subject"])
    layout = deck.get("nav", "side")
    out = []
    uri = lambda p: "file:///" + os.path.join(base, p).replace(os.sep, "/")  # noqa: E731
    face = '<span class="face"><img src="%s"></span>' % uri(deck["portrait"]) if deck.get("portrait") else ""

    def page(chapter, title, body, sub=""):
        ch = nav.index(chapter)
        rail = "".join('<li class="%s"><i>%d</i>%s</li>' % ("on" if k == ch else "", k + 1, n) for k, n in enumerate(nav))
        out.append('<div class="pg %s"><aside><b>%s</b><em>%s</em><ul>%s</ul></aside>'
                   '<main><span class="chap">CHAPTER %02d</span><h1>%s</h1><p class="sub">%s</p><div class="body">%s</div>'
                   '<footer><span>%s · %s 기출 분석</span><b>@@</b></footer></main></div>' % (
                       layout, esc(brand), esc(where), rail, ch + 1, esc(title), esc(sub), body, esc(brand), esc(where)))

    def say(pair, big=False):
        if not pair:
            return ""
        return '<div class="say%s">%s<div><b>%s</b><p>%s</p></div></div>' % (" big" if big else "", face, esc(pair[0]), esc(pair[1]))

    def look(text, chips=""):
        return '<div class="look"><b>여기를 보세요</b>%s<p>%s</p></div>' % (chips, esc(text)) if text else ""

    # 시험 범위
    units = deck.get("units", {})
    cards = "".join('<div class="rc"><i>%d</i><b>%s</b><u>%d문항 · %g점</u><p>%s</p></div>' % (
        k + 1, esc(n), v[1], v[0], esc(units.get(n, ""))) for k, (n, v) in enumerate(src[:6]))
    info = ["선택형 %d + 서답형 %d" % (len(choice), len(written)), "모두 %d문항 · %g점" % (len(items), sum(i["points"] for i in items))]
    info += ["%s %s" % (a, b) for a, b in deck.get("tiles", [])] + list(deck.get("exam_info", []))
    panel = '<div class="panel">%s%s<div class="info">%s</div></div>' % (
        face, '<strong>%s</strong>' % esc(deck["analyst"]) if deck.get("analyst") else "", "".join("<p>%s</p>" % esc(x) for x in info[:5]))
    page("시험 범위", "시험에 나온 범위", '<div class="scope"><div class="rcs">%s</div>%s</div>' % (cards, panel),
         deck.get("scope_note", meta.get("scope", "")))
    # 출제 경향
    bars = "".join('<div class="%s"><b>%s<small>%d문항</small></b><span><i style="width:%d%%"></i></span><em>%g점</em></div>' % (
        "first" if k == 0 else "", esc(n), v[1], int(v[0] / src[0][1][0] * 100), v[0]) for k, (n, v) in enumerate(src[:6]))
    finds = "".join('<div><i>%d</i><b>%s</b><p>%s</p></div>' % (k + 1, esc(a), esc(b)) for k, (a, b) in enumerate(deck.get("findings", [])[:4]))
    page("출제 경향", "출처별 배점과 총평", '<div class="trend"><div class="box"><h3>출처별 배점<u>모두 %g점</u></h3><div class="hb big">%s</div></div>'
         '<div class="finds">%s</div></div>' % (sum(i["points"] for i in items), bars, finds), "점수가 어디에서 나왔는지")
    types = [(k, v[0]) for k, v in agg(choice, "type")][:9]
    wt = [tuple(x) for x in (deck.get("written_types") or [(k, v[0]) for k, v in agg(written, "source")])] if written else []
    draw = lambda pairs: radar(pairs) if len(pairs) >= 3 else hbars(pairs)  # noqa: E731
    right = "<div><h3>서답형 %g점</h3>%s</div>" % (sum(i["points"] for i in written), draw(wt)) if wt else ""
    page("출제 경향", "유형별 배점", '<div class="radars%s"><div><h3>선택형 %g점</h3>%s</div>%s</div>' % (
        "" if len(wt) >= 3 else " one", sum(i["points"] for i in choice), draw(types), right), "어떤 물음이 몇 점이었는지")
    # 문항별 분석
    name = lambda i: "서답형 %d" % (i["no"] - first_written + 1) if i["type"] == "서술형" else "%d번" % i["no"]  # noqa: E731
    top = max(i["points"] for i in choice) if choice else 0
    notes = deck.get("table_notes", [])
    chunks = [choice[k:k + ROWS] for k in range(0, len(choice), ROWS)]
    for k, part in enumerate(chunks):
        page("문항별 분석", "문항별 분석 %d" % (k + 1), table(part, name, top) + look(notes[k] if k < len(notes) else ""),
             "%s ~ %s · 노란 줄은 %g점 문항, 붉은 줄은 난이도 상" % (name(part[0]), name(part[-1]), top))
    if written:
        tone = ["var(--solid)", "var(--dark)", "var(--bar)", "var(--soft)"]
        seg = "".join('<i style="flex:%g;background:%s;color:%s">서답형 %d · %g점</i>' % (
            w["points"], tone[k % 4], "var(--solid)" if k % 4 == 1 else "var(--dark)", k + 1, w["points"]) for k, w in enumerate(written))
        page("문항별 분석", "서답형 %d문항 분석" % len(written), '<div class="seg">%s</div>' % seg + table(written, name, 0) + say(deck.get("say")),
             "서답형 %g점" % sum(i["points"] for i in written))
    # 범위 밖 지문 출처
    rows = (deck.get("outside") or {}).get("rows", [])
    if rows:
        found = [r for r in rows if r["verdict"] in ("원전", "변형")]
        tl = "".join('<div class="tile%s"><b>%d문항 %g점</b><span>%s</span></div>' % (cls, len(part), sum(r["points"] for r in part), cap)
                     for cls, part, cap in (("", rows, "범위 밖 지문"), (" gB", found, "출처를 찾은 지문"),
                                            (" gC", [r for r in rows if r not in found], "찾지 못했거나 새로 쓴 글")))
        tr = "".join('<tr><td>%s</td><td>%g</td><td><i class="g%s">%s</i></td><td class="l">%s</td><td class="l">%s</td></tr>' % (
            esc(r["exam"]), r["points"], "B" if r in found else "C", r["verdict"], esc(r.get("source", "")), esc(r.get("changed", "")))
            for r in rows[:6])
        figs = "".join('<figure><img src="%s"><figcaption>%s · %s</figcaption></figure>' % (uri(r["img"]), esc(r["exam"]), esc(r.get("source", r["verdict"])))
                       for r in rows[:3] if r.get("img"))
        page("문항별 분석", "범위 밖 지문 출처",
             '<div class="tiles">%s</div><table class="hit"><thead><tr><th>시험 문항</th><th>배점</th><th>판정</th><th>출처</th>'
             '<th>학교가 바꾼 것</th></tr></thead><tbody>%s</tbody></table><div class="srcs">%s</div><p class="foot">%s</p>' % (
                 tl, tr, figs, esc(deck["outside"]["note"])), "범위 자료에 없던 글이 어디서 왔는지")
    # 우리 자료 대조
    if hits:
        def total(g):
            rows_ = [h for h in hits if h["grade"] == g]
            return len(rows_), sum(h["points"] for h in rows_)
        tl = "".join('<div class="tile g%s"><b>%d문항 %g점</b><span>%s</span></div>' % ((g,) + total(g) + (GRADES[g],)) for g in "ABC")
        tr = "".join('<tr><td>%s</td><td>%g</td><td>%s</td><td class="l">%s</td><td class="l">%s</td><td><i class="g%s">%s</i></td></tr>' % (
            esc(h["exam"]), h["points"], esc(h.get("unit", "")), esc(h["what"]), esc(h["ours"]), h["grade"], GRADES[h["grade"]])
            for h in sorted(hits, key=lambda h: h["grade"])[:12])
        page("우리 자료 대조", "우리 자료와 실제 시험 대조",
             '<div class="tiles">%s</div><table class="hit"><thead><tr><th>시험 문항</th><th>배점</th><th>단원</th><th>실제 출제</th>'
             '<th>우리 자료</th><th>일치</th></tr></thead><tbody>%s</tbody></table><p class="foot">%s</p>' % (tl, tr, esc(deck["hit_sources"])),
             "같은 문장, 같은 지문, 문법만 같은 것을 나누어 셉니다")
    count = 0
    for c in deck.get("compares", []):
        killer = c.get("chapter", "hit") == "killer"
        if killer:
            title = "등급을 가른 문항 · %s" % c["exam"]
        elif c["grade"] == "A":
            count += 1
            title = "적중 %d · %s" % (count, c["exam"])
        else:
            title = "%s · %s" % (HEAD[c["grade"]], c["exam"])
        side = lambda lab, cls, imgs: '<section class="%s"><h4>%s</h4>%s</section>' % (cls, lab, "".join(  # noqa: E731
            '<figure><img src="%s"><figcaption>%s</figcaption></figure>' % (uri(s), esc(cap)) for s, cap in imgs))
        chips = '<div class="chips">%s</div>' % "".join(
            "<span><em>%s</em>%s</span>" % (k, esc(c.get(f, ""))) for k, f in (("단원", "unit"), ("출제 유형", "type"), ("일치", "match")))
        page("등급을 가른 문항" if killer else "우리 자료 대조", title,
             '<div class="cmp">%s%s</div>%s' % (side("우리 자료", "our", c["ours"]), side("실제 시험", "exm", c["real"]), look(c["note"], chips)),
             c.get("sub", ""))
    if not any(c.get("chapter") == "killer" for c in deck.get("compares", [])):
        kills = [i for i in items if i["difficulty"] == "상"]
        if not kills:
            kills = sorted(items, key=lambda i: -i["points"])[:3]
        page("등급을 가른 문항", "등급을 가른 문항", table(kills[:ROWS], name, 0), "난이도 상, 없으면 배점이 큰 문항")
    # 다음 학습
    cards = "".join('<div><i>%d</i><b>%s</b><p>%s</p></div>' % (k + 1, esc(a), esc(b)) for k, (a, b) in enumerate(deck.get("cards", [])[:3]))
    if cards:
        page("다음 학습", "다음 시험까지", '<div class="cards">%s</div>%s' % (cards, say(deck.get("closing"), True)), "갈린 자리부터 메웁니다")
    weeks = "".join('<div><i>%s</i><b>%s</b><p>%s</p></div>' % (esc(w["week"]), esc(w["focus"]), esc(w["todo"])) for w in exam.get("study_plan", [])[:8])
    if weeks:
        page("다음 학습", "학습 계획", '<div class="weeks">%s</div>' % weeks, "주마다 한 가지")
    return out


def render(doc, outdir):
    """HTML 을 띄워 장마다 PNG 로 찍고, 넘친 장과 안 뜬 그림을 돌려준다."""
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "deck.html")
    io.open(path, "w", encoding="utf-8").write(doc)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        tab = browser.new_page(viewport={"width": W, "height": H})
        tab.goto("file:///" + path.replace(os.sep, "/"))
        tab.wait_for_timeout(2500)
        bad = tab.evaluate("[...document.querySelectorAll('.pg main')].map((m,i)=>[i+1,m.scrollHeight>m.clientHeight+1||m.querySelector('.body').scrollHeight>m.querySelector('.body').clientHeight+1,"
                           "[...m.querySelectorAll('img')].some(x=>!x.naturalWidth)]).filter(r=>r[1]||r[2])")
        shots = tab.query_selector_all(".pg")
        for k, el in enumerate(shots):
            el.screenshot(path=os.path.join(outdir, "%02d.png" % (k + 1)))
        browser.close()
    return len(shots), bad


def build(exam_path, deck_path, outdir):
    exam = json.load(io.open(exam_path, encoding="utf-8"))
    deck = json.load(io.open(deck_path, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(deck_path))
    theme = deck.get("theme", "yellow")
    if deck.get("nav", "side") not in ("side", "top"):
        stop("nav 는 side(왼쪽 레일) 또는 top(위쪽 탭)입니다")
    if theme not in THEMES:
        stop("theme 은 %s 가운데 하나입니다" % " · ".join(THEMES))
    check(deck, base)
    pg = pages(exam, deck, base)
    css = io.open(os.path.join(HERE, "..", "assets", "deck.css"), encoding="utf-8").read()
    var = ":root{--band:%s;--line:%s;--ink:%s;--accent:%s;--soft:%s;--bar:%s;--solid:%s;--on:%s;--dark:#222}" % THEMES[theme]
    doc = "<!doctype html><meta charset=utf-8><style>%s%s</style>%s" % (
        css, var, "".join(p.replace("@@", "%02d / %02d" % (k + 1, len(pg))) for k, p in enumerate(pg)))
    n, bad = render(doc, os.path.abspath(outdir))
    return n, bad


def contact(outdir, n):
    thumbs = [Image.open(os.path.join(outdir, "%02d.png" % (k + 1))).resize((800, 450)) for k in range(n)]
    sheet = Image.new("RGB", (2400, 450 * ((n + 2) // 3)), "white")
    for k, im in enumerate(thumbs):
        sheet.paste(im, (k % 3 * 800, k // 3 * 450))
    sheet.save(os.path.join(outdir, "00_한눈에보기.png"))


def selftest():
    """심어서 잡히는지 본다. 못 잡으면 이 빌더의 「통과」는 믿을 수 없다."""
    sample = os.path.join(HERE, "..", "examples", "sample")
    exam = os.path.join(sample, "exam.json")
    deck = json.load(io.open(os.path.join(sample, "deck.json"), encoding="utf-8"))
    caught = []
    with tempfile.TemporaryDirectory() as tmp:
        long = dict(deck, portrait=None, compares=[], hits=[], outside=None, findings=[["길게 " * 40, "넘치는 글 " * 400]] * 4)
        io.open(os.path.join(tmp, "long.json"), "w", encoding="utf-8").write(json.dumps(long, ensure_ascii=False))
        _, bad = build(exam, os.path.join(tmp, "long.json"), os.path.join(tmp, "a"))
        caught.append(any(r[1] for r in bad))
        lie = dict(deck, portrait=None, compares=[], outside=None, hits=[dict(deck["hits"][0], grade="S")])
        io.open(os.path.join(tmp, "lie.json"), "w", encoding="utf-8").write(json.dumps(lie, ensure_ascii=False))
        try:
            build(exam, os.path.join(tmp, "lie.json"), os.path.join(tmp, "b"))
            caught.append(False)
        except SystemExit:
            caught.append(True)
        guess = dict(deck, portrait=None, compares=[], hits=[], outside={"note": "견본", "rows": [{"exam": "1번", "points": 3, "verdict": "확실"}]})
        io.open(os.path.join(tmp, "guess.json"), "w", encoding="utf-8").write(json.dumps(guess, ensure_ascii=False))
        try:
            build(exam, os.path.join(tmp, "guess.json"), os.path.join(tmp, "c"))
            caught.append(False)
        except SystemExit:
            caught.append(True)
    if not all(caught):
        stop("양성 대조 실패 (넘침 잡음 %s · 없는 등급 잡음 %s · 없는 출처 판정 잡음 %s)" % tuple(caught))
    print("selftest ok (넘치는 장, 없는 등급, 없는 출처 판정을 모두 잡았습니다)")


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    if argv[1:] == ["--selftest"]:
        return selftest()
    if len(argv) != 4:
        sys.exit(__doc__)
    n, bad = build(argv[1], argv[2], argv[3])
    if n == 0:
        stop("만들어진 장이 0장입니다")
    if bad:
        stop("넘치거나 그림이 안 뜬 장이 있습니다 [장, 넘침, 그림 빠짐]: %s" % bad)
    contact(os.path.abspath(argv[3]), n)
    print("deck ok (%d장 · 넘친 장 0 · 빠진 그림 0)" % n)


if __name__ == "__main__":
    main(sys.argv)
