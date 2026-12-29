# 129. 결론을 미루는 것이 늘 유리한가: 서스펜스·커리오시티·서프라이즈, 그리고 스포일러

**작성**: 2026-12-29, 129회차, 훅·유지율 연구팀
**목적**: 우리 편집은 "결론을 아껴 뒀다가 마지막에 준다"를 기본으로 해 왔다. 091(정보 격차)은 "무엇을 감출지"를 다뤘지만, **"결론을 언제 말할지"**는 정한 적이 없다. 이번 회차는 (1) 이야기 구조가 즐거움을 만드는 세 가지 방식, (2) 결말을 미리 알려주면 재미가 실제로 줄어드는지, (3) 정보형·서사형에서 결론을 언제 놓을지를 원문으로 확인한다.

## 1. 출처 (열람일 2026-12-29 KST)

| # | 문헌 | URL | 열람 범위 |
|---|---|---|---|
| S1 | Brewer & Lichtenstein (1982), "Stories Are to Entertain: A Structural-Affect Theory of Stories", Center for the Study of Reading, Technical Report No. 265 | https://www.ideals.illinois.edu/items/17648/bitstreams/63415/data.pdf | 원문 PDF(서프라이즈·서스펜스·커리오시티 절) |
| S2 | Leavitt & Christenfeld (2011), "Story Spoilers Don't Spoil Stories", *Psychological Science* 22(9), 1152–1154 | https://bear.warrington.ufl.edu/brenner/mar7588/Papers/leavitt-Psychological%20Science-2011.pdf | 원문 PDF(서론·결과·논의) |

## 2. 핵심 주장

### 2.1 즐거움을 만드는 구조는 세 가지다 (S1)
S1은 세 가지 담화 구조를 구분한다.
- **서프라이즈**: "the critical information from the beginning of the event structure is omitted from the discourse, without letting the reader know that it has been omitted." → 감췄다는 사실조차 모른다.
- **서스펜스**: 사건 구조에는 결과가 있지만 담화에서 결과를 늦게 제시해 독자를 긴장시킨다. 예시로 든 문장: "the sound of a shot and the window broke. Charles fell dead."에 대해 "it is the reader's affect that is crucial. In this case, the reader is placed in suspense, while the character doesn't know that he is in danger."
- **커리오시티**: "a significant event early in the sequence. In a curiosity discourse organization the significant event is omitted from the discourse, but (unlike surprise) the reader is given enough information to know that the event is missing."

**핵심: 서프라이즈와 커리오시티의 차이는 "빠졌다는 걸 알게 하느냐"다.**

### 2.2 스포일러는 재미를 줄이지 않았다. 오히려 늘렸다 (S2)
S2는 세 실험에서 반전 이야기·추리물·문학적 이야기를 스포일러 유무로 나눠 읽게 했다. 결과 원문: "Subjects significantly preferred spoiled over unspoiled stories in the case of both the ironic-twist stories (6.20 vs. 5.79), p = .013, Cohen's d = 0.18, and the mysteries (7.29 vs. 6.60), p = .001, d = 0.34."
반면 문학적 이야기는 "The evocative stories were appreciated less" — **장르에 따라 방향이 다르다.**

### 2.3 이득은 "외부 스포일러"에만 있었다 (S2)
S2 논의 원문: "it was only spoilers external to the stories that enhanced readers' delight; there was no benefit to our editing the stories themselves."
**즉 결말을 미리 알려주는 것(외부 정보)과, 이야기 자체를 결말부터 보여주게 편집하는 것은 다르다.** 후자에는 이득이 없었다.

### 2.4 종합
- "결론을 미루면 더 재미있다"는 **장르에 따라 참이 아니다.**
- 반전·추리형은 결말을 알아도 즐거움이 줄지 않았다(오히려 늘었다).
- 문학·정서형은 스포일러가 즐거움을 낮췄다.
- 감출 때는 **감췄다는 신호**를 주는 편(커리오시티)이 아무 신호 없이 감추는 편(서프라이즈)보다 시청자가 덜 불안해진다(S1의 구분).
- **읽기 실험이다.** 영상 유지율과 같지 않다.

## 3. 우리 파이프라인 적용 지시 (렌더러 · QC)

### A. 구조 선택 (P0)
1. **한 편에 구조 1개.** 정보형·서사형·반전형 중 무엇인지 기획 단계에서 태그한다.
2. **정보형(설명·실용)은 첫 15초에 결론·답을 말한다.** 미루지 않는다(S2의 장르 의존 결과, 추정).
3. **서사형(사연·사건)은 결과를 30~70%에 배치**한다(107의 정점 규칙과 결합).
4. **반전형은 "감춘 것이 있다"는 신호를 준다.** 아무 신호 없이 감추면 서프라이즈가 되고, 신호를 주면 커리오시티가 된다(S1).
5. **결말을 영상 안에서 먼저 보여주는 편집(하이라이트 선행)은 금지**(113). S2에서 이득이 없었던 쪽이다.
6. 설명란·고정 댓글·시리즈 예고에 결말을 노출하지 않는다(S2의 외부 스포일러 이득은 독자 실험이며 우리 채널에 일반화되지 않는다).

### B. QC 지표 (P0)
1. 구조 태그(정보형/서사형/반전형)와 구조 개수(2 이상 경고).
2. 정보형: 결론 제시 시각(15초 초과 경고).
3. 서사형: 결과 노출 시각(30~70% 이탈 경고).
4. 반전형: 감춤 신호 유무(신호 0이면 서프라이즈로 분류하고 사유 기록).
5. 하이라이트 선행 컷 수(0 목표).
6. 설명란·고정 댓글의 결말 노출 여부.

## 4. 확실성 등급

| 항목 | 값 | 등급 | 근거 |
|---|---|---|---|
| 세 구조(서프라이즈·서스펜스·커리오시티) 구분 | - | 외부실측 | S1(이론+실험) |
| 서프라이즈와 커리오시티의 차이는 "빠졌다는 신호" | - | 외부실측 | S1 |
| 반전·추리 이야기는 스포일러가 선호를 높임 | 6.20 vs 5.79, 7.29 vs 6.60 | 외부실측 | S2(3실험, 단편 읽기) |
| 문학적 이야기는 스포일러가 선호를 낮춤 | - | 외부실측 | S2 |
| 외부 스포일러만 이득, 편집으로 결말 노출은 이득 없음 | - | 외부실측 | S2 |
| 정보형 15초 결론·서사형 30~70% | - | 추정 | 자체 규칙 |
| 영상 유지율에서의 효과 | - | 미확인 | 연구 없음 |

## 5. 이번 회차의 한계
- S2는 **짧은 글 읽기** 실험이다. 영상 시청과 매체가 다르고, 표본도 대학생 규모다.
- S2의 효과 크기는 작다(d=0.18, d=0.34). "스포일러가 재미를 크게 높인다"로 읽으면 안 된다.
- S1은 **1982년 기술보고서**이며 이야기 담화 이론이다. 영상 편집 규칙으로 옮기는 것은 내 해석이다.
- "15초", "30~70%", "감춤 신호"는 실험값이 아니라 **내 판단(추정)**이다.
- 우리 채널에서 구조 유형과 유지율의 관계는 측정한 적이 없다(미확인).

## 6. 다음 회차 후보
- 장르별 규칙 차이: 정보형·감정형·실용형에서 같은 규칙이 통하는가.
- 챕터 경계에 재획득 신호를 겹쳐도 되는가(119·121 후속).
- 업로드 비교의 교란 요인(시간대·노출) 통제(126 후속).
- 세로 안전 영역의 실제 수치(플랫폼 UI 점유 비율).

## 7. 팀 경계 확인
- **091(정보 격차)**와 구분된다. 091은 "무엇을 감출 것인가", 이번 회차는 **"결론을 언제 말할 것인가"**다.
- **097(서사 몰입)**·**107(피크엔드)**·**113(하이라이트 선행 금지)**의 규칙과 정합한다. 107의 정점 위치와 129의 결과 노출 시각은 같은 값을 가리킨다(30~70%).
- **114(루프)**의 질문 루프는 커리오시티 구조의 한 형태로 본다. 충돌하지 않는다.
- 대본의 서사 기법 자체는 humanization/ 소관이므로, 나는 **구조 선택과 노출 시각**만 정했다.
- **저장소 교차 확인은 이번에도 하지 못했다**(GitHub API 403, 계정 정지 상태 지속). 커밋 전 담당자가 retention/·humanization/·video-quality/를 대조해 주기 바란다.
