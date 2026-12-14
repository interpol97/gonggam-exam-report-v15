"""게이트가 부르는 작은 검사 셋.  python gates/checks.py <crop_stop|title|names>"""
import io
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SAMPLE = os.path.join(ROOT, "examples", "sample")


def crop_stop():
    """양성 대조: 없는 글자를 찾으라고 하면 hit_crop 이 멈춰야 한다."""
    jobs = json.load(io.open(os.path.join(SAMPLE, "crops.json"), encoding="utf-8"))
    jobs[0]["rings"] = ["this text is not on the page"]
    bad = os.path.join(SAMPLE, "_bad_crops.json")
    io.open(bad, "w", encoding="utf-8").write(json.dumps(jobs))
    try:
        with tempfile.TemporaryDirectory() as tmp:
            run = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "hit_crop.py"), bad, "--out", tmp], capture_output=True)
    finally:
        os.remove(bad)
    if run.returncode == 0:
        sys.exit("실패: 없는 글자인데 멈추지 않았습니다")
    print("crop stop ok (없는 글자에서 멈춤)")


def title():
    """「적중」 은 등급 A 장 제목에만 붙는다."""
    doc = io.open(os.path.join(ROOT, ".gatework", "out", "deck.html"), encoding="utf-8").read()
    heads = re.findall(r"<h1>(.*?)</h1>", doc)
    deck = json.load(io.open(os.path.join(SAMPLE, "deck.json"), encoding="utf-8"))
    want = sum(1 for c in deck["compares"] if c.get("chapter", "hit") == "hit" and c["grade"] == "A")
    got = [h for h in heads if h.startswith("적중")]
    if not heads or len(got) != want or want == 0:
        sys.exit("실패: 제목 %d개 가운데 적중 %d개, 등급 A 장은 %d개" % (len(heads), len(got), want))
    print("title ok (제목 %d개 · 적중 %d개 = 등급 A 장 %d개)" % (len(heads), len(got), want))


def names():
    """ver1 · ver2 와 이름이 겹치지 않고, 폴더 이름과 SKILL.md 이름이 같다."""
    folder = os.path.basename(os.path.abspath(ROOT))
    head = io.open(os.path.join(ROOT, "SKILL.md"), encoding="utf-8").read()
    name = re.search(r"^name: (.+)$", head, re.M).group(1).strip()
    taken = {"gonggam-exam-report", "gonggam-exam-report-v2", "gonggam-exam-match", "gonggam-exam-match-v2"}
    if name != folder or name in taken:
        sys.exit("실패: 이름 %s · 폴더 %s" % (name, folder))
    print("names ok (%s · 다른 버전 %d개와 겹치지 않음)" % (name, len(taken)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    {"crop_stop": crop_stop, "title": title, "names": names}[sys.argv[1]]()
