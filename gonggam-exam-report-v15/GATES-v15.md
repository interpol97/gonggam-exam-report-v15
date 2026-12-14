# Gates: 기출 분석 덱 ver1.5

Scope: `SPEC-v15.md` 의 A1~A6. 견본(지어낸 학교·지어낸 자료)으로 잰다.
체커: `python <gonggam-gates>/scripts/gate.py GATES-v15.md` (스킬 폴더 뿌리에서).
눈으로 볼 것(동그라미가 맞는 자리에 있는가)은 G8 이고 기계가 재지 못한다.

---

- [x] G1: 견본 재료가 만들어진다
  EVIDENCE: 2026-12-14T18:54:28 exit=0 match=yes cwd=C:\dev\apps\gonggam-claude-plugins-examv2\plugins\gonggam-exam-report\skills\gonggam-exam-report-v15 shell=cmd.exe sha256=6694886f04b6 bytes=44 0.4s tools=make_sample.py:01eaf535
  CHECK: python scripts/make_sample.py
  EXPECT: sample ok

- [x] G2: PDF 와 사진에서 그림이 잘리고 색연필 표시가 얹힌다
  EVIDENCE: 2026-12-14T18:54:28 exit=0 match=yes cwd=C:\dev\apps\gonggam-claude-plugins-examv2\plugins\gonggam-exam-report\skills\gonggam-exam-report-v15 shell=cmd.exe sha256=4d4389292021 bytes=42 0.4s tools=hit_crop.py:8592bd13
  CHECK: python scripts/hit_crop.py examples/sample/crops.json
  EXPECT: crop ok (그림 3 · 색연필 표시 5)

- [x] G3: **양성 대조** 없는 글자를 찾으라고 하면 멈춘다
  EVIDENCE: 2026-12-14T18:54:28 exit=0 match=yes cwd=C:\dev\apps\gonggam-claude-plugins-examv2\plugins\gonggam-exam-report\skills\gonggam-exam-report-v15 shell=cmd.exe sha256=923482f17e3b bytes=43 0.4s tools=checks.py:74198c0a
  CHECK: python gates/checks.py crop_stop
  EXPECT: crop stop ok

- [x] G4: 견본 덱이 구워지고 넘친 장과 빠진 그림이 0 이다
  EVIDENCE: 2026-12-14T18:54:28 exit=0 match=yes cwd=C:\dev\apps\gonggam-claude-plugins-examv2\plugins\gonggam-exam-report\skills\gonggam-exam-report-v15 shell=cmd.exe sha256=2b84f34a27db bytes=52 5.8s tools=deck_build.py:19526153
  CHECK: python scripts/deck_build.py examples/sample/exam.json examples/sample/deck.json .gatework/out
  EXPECT: 넘친 장 0 · 빠진 그림 0

- [x] G5: **양성 대조** 넘치는 글과 없는 등급을 심으면 잡는다
  EVIDENCE: 2026-12-14T18:54:28 exit=0 match=yes cwd=C:\dev\apps\gonggam-claude-plugins-examv2\plugins\gonggam-exam-report\skills\gonggam-exam-report-v15 shell=cmd.exe sha256=82678928d0d4 bytes=72 5.1s tools=deck_build.py:19526153
  CHECK: python scripts/deck_build.py --selftest
  EXPECT: selftest ok

- [x] G6: 「적중」 은 등급 A 장 제목에만 붙는다
  EVIDENCE: 2026-12-14T18:54:28 exit=0 match=yes cwd=C:\dev\apps\gonggam-claude-plugins-examv2\plugins\gonggam-exam-report\skills\gonggam-exam-report-v15 shell=cmd.exe sha256=a1a840c65e46 bytes=60 0.2s tools=checks.py:74198c0a
  CHECK: python gates/checks.py title
  EXPECT: title ok

- [x] G7: ver1 · ver2 와 스킬 이름이 겹치지 않는다
  EVIDENCE: 2026-12-14T18:54:28 exit=0 match=yes cwd=C:\dev\apps\gonggam-claude-plugins-examv2\plugins\gonggam-exam-report\skills\gonggam-exam-report-v15 shell=cmd.exe sha256=ee7682f91d5f bytes=78 0.1s tools=checks.py:74198c0a
  CHECK: python gates/checks.py names
  EXPECT: names ok

- [ ] G8: 실제 시험으로 낸 덱을 사람이 열어 동그라미 자리를 확인했다
  MANUAL: 원장님이 대조 장을 보고 확인
