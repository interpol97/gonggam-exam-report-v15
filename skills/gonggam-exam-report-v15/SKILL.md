---
name: gonggam-exam-report-v15
description: 기출 분석을 16:9 덱(PNG)으로 낸다. 왼쪽 사이드 레일(목차)과 큼직한 레이다, 문항 표, 그리고 **우리 자료 그림을 실제 시험지 옆에 나란히 넣는 대조 장**이 한 벌로 나온다. 우리 자료 PDF 와 시험지 사진에서 짝이 되는 자리를 잘라 빨강 색연필 동그라미와 체크를 얹는 일까지 스크립트가 한다. "기출 분석 덱", "사이드바 분석지", "이미지 삽입형 분석지", "적중 비교 슬라이드", "우리 자료 넣어서 분석 보고서", "설명회용 기출 분석 PNG" 같은 요청이면 적용한다. A4 리포트는 ver1(gonggam-exam-report), 그림 꼴을 골라 조판하는 A4 리포트는 ver2(gonggam-exam-report-v2)가 맡는다. 이 스킬은 그 둘이 만든 exam.json 을 받아 **덱으로 내는 층**이다.
---

# 공감에듀 기출 분석 덱 (ver1.5)

ver1·ver2 가 읽어 둔 `exam.json` 한 개와, 사람이 확인한 대조 내용 `deck.json` 한 개로 16:9 PNG 덱을 낸다.
시험지를 읽는 일(판독·유형·난이도)은 여기서 하지 않는다. ver1 이나 ver2 로 먼저 `exam.json` 을 만든다.

| 버전 | 스킬 이름 | 내는 것 |
|---|---|---|
| ver1 | `gonggam-exam-report` | A4 리포트 |
| **ver1.5** | **`gonggam-exam-report-v15`** | **16:9 덱 PNG (사이드 레일 · 그림 삽입 · 대조 장)** |
| ver2 | `gonggam-exam-report-v2` | 그림 꼴을 고르는 A4 상세본 · 요약본 |

세 스킬은 이름과 폴더가 달라 함께 깔아도 부딪치지 않는다.

## 순서

1. **exam.json 을 받는다.** 없으면 ver1 이나 ver2 로 시험지를 먼저 읽는다.
2. **대조한다.** 우리 자료(동형 모의고사·직보·문법 문제집 등)의 원고나 PDF 에서 시험 문항과 짝이 되는 자리를 찾는다.
   등급은 `references/match-rules.md` 의 셋(A·B·C)뿐이다. **글자를 찾아보고 눈으로 맞댄 것만** 적는다.
   범위 자료에 없는 지문이 있으면 `references/source-probe.md` 대로 출처를 찾고 작업 폴더에 `외부지문_출처.md` 를 남긴다.
3. **자른다.** `crops.json` 을 쓰고 `python scripts/hit_crop.py crops.json`.
   PDF 는 찾을 글자를 주면 그 자리에 동그라미와 체크가 얹힌다. 사진은 화소 상자를 준다. 잘린 그림은 반드시 열어 본다.
4. **deck.json 을 쓴다.** 꼴은 `references/deck-json.md`. 제목의 「적중」 은 적지 않는다. 등급 A 인 장에만 빌더가 붙인다.
5. **굽는다.** `python scripts/deck_build.py exam.json deck.json <출력폴더>` → `01.png …` 과 `00_한눈에보기.png`.
6. **본다.** 한눈에보기와 대조 장을 열어 동그라미가 맞는 자리에 있는지 확인한다.

처음 써 보려면: `python scripts/make_sample.py` → `python scripts/hit_crop.py examples/sample/crops.json` →
`python scripts/deck_build.py examples/sample/exam.json examples/sample/deck.json out`.

## 지면에 들어가는 것

챕터 알약과 밑줄 제목, 번호 동그라미 카드, 인물 패널(동그란 사진 · 이름표 · 시험 정보), 첫 막대만 짙은 가로 막대, 큼직한 레이다,
짙은 머리 표(유형 글자색 · 최고 배점 노란 줄 · 난이도 상 붉은 줄 · 소계 줄), 서답형 배점 띠, 「여기를 보세요」 상자,
테이프 붙인 사진틀, 번호 붙인 학습 카드 셋, 짙은 마무리 띠, 아래 꼬리줄(학원 · 시험 · 쪽 번호).

## 지키는 것

- **「적중」 은 같은 문장이 나온 경우(A)에만 쓴다.** 같은 지문(B)과 같은 문법(C)은 따로 세고 그 이름으로 부른다. 합쳐서 한 숫자로 말하지 않는다.
- **무엇과 대조했는지, 자료 제작일과 시험일을 적는다**(`hit_sources`). 비면 빌더가 멈춘다.
- **확인하지 않은 짝은 넣지 않는다.** 등급 표(`hits`)에 없는 문항은 대조 장을 만들 수 없다.
- 학생 답안이 찍힌 시험지 사진은 이름·번호가 보이지 않게 자른다. 저장소에는 실제 시험지와 학생 답안을 올리지 않는다.
- 목차는 `nav` 둘(side 왼쪽 레일 · top 위쪽 탭), 색은 `theme` 셋(yellow 중등 · navy 고등 · mint). 판면은 공감에듀 것이다. 남의 덱을 본떠 색·꼴을 맞추지 않는다(`references/match-rules.md` 끝).
- 넘치는 장, 안 뜨는 그림, 없는 등급은 빌더가 exit 1 로 막는다. 완료 판정은 `GATES-v15.md` 가 한다.

## 필요한 것

Python 3.10+, `pip install pymupdf pillow playwright` 와 `playwright install chromium`. 글꼴은 Pretendard 와 Jua 를 웹에서 받는다(오프라인이면 맑은 고딕).
