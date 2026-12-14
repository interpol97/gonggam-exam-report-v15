# 공감에듀 기출 분석 덱 ver1.5

기출 분석을 16:9 PNG 덱으로 냅니다. 왼쪽에 목차 레일, 큼직한 레이다, 문항 표, 그리고 **우리 자료 그림을 실제 시험지 옆에 나란히 놓는 대조 장**이 한 벌로 나옵니다.

| 버전 | 스킬 이름 | 내는 것 |
|---|---|---|
| ver1 | `gonggam-exam-report` | A4 리포트 |
| **ver1.5** | **`gonggam-exam-report-v15`** | **16:9 덱 PNG** |
| ver2 | `gonggam-exam-report-v2` | 그림 꼴을 고르는 A4 상세본 · 요약본 |

이름과 폴더가 달라 세 버전을 함께 깔아도 부딪치지 않습니다. 시험지를 읽는 일은 ver1 이나 ver2 가 하고, 이 스킬은 그 결과(`exam.json`)를 받아 덱으로 냅니다.

## 깔기

```
/plugin marketplace add interpol97/gonggam-exam-report-v15
/plugin install gonggam-exam-report-v15@gonggam-exam-report-v15
```

필요한 것: Python 3.10 이상, `pip install pymupdf pillow playwright`, `playwright install chromium`.

## 써 보기

```
cd skills/gonggam-exam-report-v15
python scripts/make_sample.py
python scripts/hit_crop.py examples/sample/crops.json
python scripts/deck_build.py examples/sample/exam.json examples/sample/deck.json out
```

`out/00_한눈에보기.png` 을 열면 전체가 보입니다. 견본은 지어낸 학교와 지어낸 자료입니다.

## 알아 둘 것

- 「적중」 이라는 말은 **같은 문장이 나온 경우**에만 붙습니다. 같은 지문, 같은 문법은 따로 셉니다.
- 무엇과 대조했는지와 자료 제작일·시험일을 적지 않으면 덱이 만들어지지 않습니다.
- 대조 등급은 사람이 읽고 정합니다. 자동으로 판정하지 않습니다.
- 실제 시험지와 학생 답안은 저장소에 올리지 마세요.

MIT License
