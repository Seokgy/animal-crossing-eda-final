# 한국인은 왜 힐링 게임에서도 열심히 살까?

탐색적데이터분석 · 3조 물음표  
[고석균 (20243830)](https://github.com/Seokgy/animal-crossing-eda-final) · [손채영 (20243833)](https://github.com/young3793/animal-crossing-eda-final) · [이동규 (20243831)](https://github.com/ldk111903-sudo/animal-crossing-eda-final)

[논문 원문과 분야별 참고자료](References/README.md)

## 연구 배경과 목적

동물의 숲에서 집을 꾸미려다 대출부터 갚고 싶어지는 순간이 있다. 여가를 즐기기 위해 목표부터 끝내려는 걸까? 아니면 그 과정도 즐거운 걸까? 한국 이용자가 먼저 돈을 모은다는 인상에서 출발해, 행동 기록·설문·보상 실험이 각각 어디까지 설명하는지 살폈다.

**연구 질문**　국가별 게임 동기는 어떻게 다른가? 목표를 빨리 이뤘다는 느낌은 즐거움과 함께 나타나는가? 보상을 선택할 때 걸린 시간과 결과를 받았을 때의 뇌 통계는 함께 변하는가?

**연구 흐름**　게임 경제 → 국가별 동기 → 실제 이용시간 → 재미와 즐거움 → 성취 → 미래 보상 → 뇌 보상체계 → 문화와 사회 → 여가의 의미

## 자료와 분석

[자료별 출처·입력·코드](Reward-EDA/data/DATA_REGISTRY.csv) · [공개 파일과 전처리](Reward-EDA/data/README.md) · [실행 방법](Reward-EDA/README.md)

품목의 색상 등 변형을 합치고 무 가격은 매입가와 12개 매도 호가가 있는 주만 비교했다. 설문은 같은 응답자의 문항을 짝지어 순위상관과 이용 빈도 보정 부분상관을 구했다. 미국 모집 로그는 설문 전 14일의 이용시간을 합산하고 시간 조건을 바꿔 비교했다. 별도 실험에서는 같은 사람의 두 조건 차이를 계산하고 참가자 단위 재표집과 순열검정을 사용했다.

[YouTube-EDA · 동물의 숲 영상 제목과 댓글을 어떻게 구분했나](YouTube-EDA/README.md) — 별도 탐색 작업의 수집 절차, 언어별 판정 코드와 공개 제한을 정리했다. 영상 속 표현만으로 실제 플레이 순서를 판단하지 않는다.

## 무엇을 확인했나

|질문|관찰한 결과와 해석|
|---|---|
|돈을 모을 목표가 생기는 이유는?|아이템 5,605행을 1,458종으로 정리했다. 주택 대출 누계는 5,696,000벨이다. 무 가격 104주 중 21주는 최고 매도가도 매입가보다 낮았다. 경제적 목표와 위험은 보이지만 개인이 언제 상환했는지는 알 수 없다.|
|한국 표본에서는 경쟁이 앞섰나?|5개국 연구의 한국 72명은 여가 약 4.0점, 경쟁 약 2.6점이었다. 논문 그림 판독치다. 한영 영상 4편의 기존 기록으로 국적과 최초 행동은 판단하지 않았다.|
|오래 할수록 즐거웠나?|옥스퍼드 이용시간과 즐거움의 ρ는 2,371명에서 0.208, 엄격한 조건의 387명에서 0.128이었다. 표본과 합산 시간이 함께 바뀐다.|
|목표에 빨리 도달했다고 느끼면?|640명에서 목표 달성 체감과 재미의 ρ는 0.282, 즐거움은 0.407이었다. 이용 빈도 보정 후 즐거움은 0.366(636명)이었다. 성공감과 행복감도 함께 높았다(ρ=0.455). 유사한 두 문항을 독립된 감정으로 단정하지 않았다.|
|한국 거주자가 미래 보상을 더 기다렸나?|61개국의 시간할인 점수 차이는 한국 거주자−기타 −0.543점이었다. 95% 구간 [−1.207, 0.085]이 0을 포함해 방향을 확정하기 어렵다.|
|선택과 결과 처리의 개인차는 연결됐나?|사회−금전 선택 시간은 평균 +0.223초(57명), 피드백 관련 복측선조체 ROI 차이는 −0.051 Z(44명)였다. 공통 44명에서 두 차이의 ρ=−0.010, 순열 p=0.953이었다. 두 지표가 함께 커지는 양상은 뚜렷하지 않았다.|
|문화와 현대사회는 어떤 맥락을 주나?|한미 비교 실험은 절대 수익과 상대 수익을 구분했다. PISA 2018 한국의 학교 경쟁 인식은 73%, 협력은 68%였다. 사회적 비교가 목표에 의미를 줄 가능성은 있지만 같은 사람이 두 성향을 보이는지 알 수 없다.|

## 대표 그림

![640명 설문의 재미와 즐거움 및 목표 달성 체감](Reward-EDA/enhancements/visualization/figures/fun_enhanced.png)

![선택 시간 차이와 피드백 ROI 차이의 연결](Reward-EDA/enhancements/neuroscience/figures/brain_behavior/linked_enhanced.png)

[최종 결과 157행](Reward-EDA/data/processed/FINAL_VERIFIED_RESULTS.csv) · [권장 그림 56종](Reward-EDA/enhancements/documentation/FIGURE_CATALOG.csv) · [뇌 통계지도](Reward-EDA/enhancements/neuroscience/figures/fmri/triplanar_enhanced.png)

## 결론과 한계

**목표를 이루는 과정 자체가 즐거운 여가의 일부일 수 있다.** 직접 확인된 근거는 성취 관련 응답과 긍정적 경험 사이의 양의 관련성이다. 국가별 상환 순서, 상환 이후 이탈, 심리적 회복 효과는 측정하지 않았다. 보상 실험 참가자와 게임 이용자는 다른 집단이다. 게임 중 뇌 활동이나 국가별 선천적 차이를 추론할 수 없다.

## 폴더와 실행

Reward-EDA 아래 [code](Reward-EDA/code/)는 기본 분석, [data](Reward-EDA/data/)는 제출 자료, [reference](Reward-EDA/reference/)는 기존 입력표, [graphs](Reward-EDA/graphs/)는 기본 그림, [enhancements](Reward-EDA/enhancements/)는 보완 코드·표·그림이다.

Python 3.12에서 Reward-EDA로 이동한 뒤 `python data/verify_data.py`로 제출 자료를 확인한다. [환경 설치](Reward-EDA/README.md) 후 `python run_public.py`는 공개 입력에서 아이템 가격·대출·집단 뇌지도·공표 통계를 직접 계산한다. 전체 분석은 [설치와 원자료 복원 절차](Reward-EDA/README.md)를 마친 후 `python enhancements/run_enhancements.py --all`로 실행한다. 공개 파일만으로 개인별 분석을 재현할 수 없다.

## 참고문헌

[Vuong 등(2021)](https://doi.org/10.1162/dint_a_00111) · [Johannes 등(2021)](https://doi.org/10.1098/rsos.202049) · [Ruggeri 등(2022)](https://doi.org/10.1038/s41562-022-01392-w) · [Wyngaarden 등(2024)](https://doi.org/10.1093/scan/nsae033) · [자료별 인용과 이용 조건](Reward-EDA/enhancements/documentation/REFERENCES.md)
