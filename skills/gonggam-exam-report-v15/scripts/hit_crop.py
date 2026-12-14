"""우리 자료 PDF 와 시험지 사진에서 짝이 되는 자리를 잘라 빨강 색연필 표시를 얹는다.

쓰기:  python hit_crop.py <crops.json> [--out <폴더>]
crops.json 은 목록이다. 경로는 crops.json 이 있는 폴더 기준.
  PDF  : {"out":"o12.jpg","pdf":"ours.pdf","page":20,"clip":[x0,y0,x1,y1],"rings":["call me Sunny"],"ticks":["28."]}
         clip 은 PDF 포인트. rings·ticks 는 clip 안에서 찾을 글자(n번째를 쓰려면 ["글자", n]).
  사진 : {"out":"e12.jpg","photo":"exam_p3.jpg","box":[x0,y0,x1,y1],"rings":[[x0,y0,x1,y1]]}
         box 는 사진 화소, rings 는 잘라낸 그림 안의 화소.
찾을 글자가 clip 안에 없으면 멈춘다. 표시를 엉뚱한 자리에 얹느니 안 만드는 편이 낫다.
"""
import io
import json
import math
import os
import random
import sys

import fitz
from PIL import Image, ImageDraw

ZOOM = 220 / 72
RED = (224, 40, 36)


def ring(draw, box, seed):
    """손으로 두세 번 돌린 동그라미."""
    random.seed(seed)
    x0, y0, x1, y1 = box
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    for turn in range(3):
        start = random.uniform(0, 6.28)
        pts = []
        for deg in range(0, 400, 6):
            a = start + math.radians(deg)
            wob = 1 + random.uniform(-0.035, 0.035) + turn * 0.02
            pts.append((cx + rx * wob * math.cos(a) + random.uniform(-1.2, 1.2),
                        cy + ry * wob * math.sin(a) + random.uniform(-1.2, 1.2)))
        draw.line(pts, fill=RED + (150,), width=random.choice([4, 5, 6]), joint="curve")


def tick(draw, x, y, seed, size=46):
    """문항 번호 옆 체크."""
    random.seed(seed)
    for _ in range(3):
        j = lambda: random.uniform(-2.5, 2.5)  # noqa: E731
        draw.line([(x + j(), y + size * 0.45 + j()), (x + size * 0.38 + j(), y + size + j()),
                   (x + size * 1.25 + j(), y - size * 0.25 + j())],
                  fill=RED + (165,), width=random.choice([6, 7, 8]), joint="curve")


def finish(im, marks, path):
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for n, m in enumerate(marks):
        if m[0] == "ring":
            ring(draw, m[1], n + 1)
        else:
            tick(draw, m[1], m[2], n + 7)
    Image.alpha_composite(im.convert("RGBA"), layer).convert("RGB").save(path, quality=90)


def find(page, clip, key, job):
    text, nth = (key, 0) if isinstance(key, str) else key
    hits = [h for h in page.search_for(text) if clip.contains(h)]
    if not hits or nth >= len(hits) or nth < -len(hits):
        sys.exit("멈춤: %s 의 clip 안에 「%s」 가 없습니다 (찾은 수 %d)" % (job["out"], text, len(hits)))
    return hits[nth]


def from_pdf(job, base, path):
    page = fitz.open(os.path.join(base, job["pdf"]))[job["page"] - 1]
    clip = fitz.Rect(*job["clip"])
    px = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    im = Image.frombytes("RGB", (px.width, px.height), px.samples)
    marks = []
    for key in job.get("rings", []):
        r = find(page, clip, key, job)
        marks.append(("ring", ((r.x0 - clip.x0) * ZOOM - 16, (r.y0 - clip.y0) * ZOOM - 12,
                               (r.x1 - clip.x0) * ZOOM + 16, (r.y1 - clip.y0) * ZOOM + 12)))
    for key in job.get("ticks", []):
        r = find(page, clip, key, job)
        marks.append(("tick", max(2, (r.x0 - clip.x0) * ZOOM - 14), (r.y0 - clip.y0) * ZOOM - 14))
    finish(im, marks, path)
    return len(marks)


def from_photo(job, base, path):
    im = Image.open(os.path.join(base, job["photo"])).crop(tuple(job["box"]))
    marks = [("ring", tuple(r)) for r in job.get("rings", [])]
    for r in job.get("rings", []):
        if not (0 <= r[0] < r[2] <= im.width and 0 <= r[1] < r[3] <= im.height):
            sys.exit("멈춤: %s 의 동그라미 %s 가 잘라낸 그림(%dx%d) 밖입니다" % (job["out"], r, im.width, im.height))
    finish(im, marks, path)
    return len(marks)


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    if len(argv) < 2:
        sys.exit(__doc__)
    spec = os.path.abspath(argv[1])
    base = os.path.dirname(spec)
    out = os.path.abspath(argv[argv.index("--out") + 1]) if "--out" in argv else base
    os.makedirs(out, exist_ok=True)
    jobs = json.load(io.open(spec, encoding="utf-8"))
    if not jobs:
        sys.exit("멈춤: crops.json 에 자를 것이 0개입니다")
    marks = 0
    for job in jobs:
        path = os.path.join(out, job["out"])
        marks += from_pdf(job, base, path) if "pdf" in job else from_photo(job, base, path)
    print("crop ok (그림 %d · 색연필 표시 %d)" % (len(jobs), marks))


if __name__ == "__main__":
    main(sys.argv)
