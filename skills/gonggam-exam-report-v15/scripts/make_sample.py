"""견본 재료를 만든다 (가상의 학교 · 가상의 자료). 게이트와 처음 써 보는 사람이 쓴다.

쓰기:  python make_sample.py        → examples/sample/ours.pdf, exam_photo.jpg
실제 시험지나 학생 답안은 이 저장소에 넣지 않는다. 견본은 전부 이 스크립트가 지어낸 것이다.
"""
import os

import fitz
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "sample")
OURS = ["7. Which sentence has the same structure as (A)?", "(A) They call it the Lantern Night.", "1) My friends call me Sunny.",
        "2) She called me last night.", "3) He gave me a nice present.", "", "8. Rewrite the two sentences as one.",
        "Mina started to learn the cello in 2022.", "She still learns it."]
REAL = ["12. Which sentence has the same form as (A)?", "(A) They call it the Lantern Night.", "1) Susan calls her loudly.",
        "2) Minsu named his dog Suzy.", "3) Jane made me a cake."]


def main():
    doc = fitz.open()
    page = doc.new_page()
    for k, line in enumerate(OURS):
        page.insert_text((60, 80 + k * 24), line, fontsize=13)
    doc.save(os.path.join(OUT, "ours.pdf"))
    im = Image.new("RGB", (900, 420), (226, 226, 222))
    draw = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype("arial.ttf", 30)
    except OSError:
        font = ImageFont.load_default()
    for k, line in enumerate(REAL):
        draw.text((40, 40 + k * 62), line, fill=(40, 40, 40), font=font)
    im.save(os.path.join(OUT, "exam_photo.jpg"), quality=90)
    print("sample ok (ours.pdf · exam_photo.jpg)")


if __name__ == "__main__":
    main()
