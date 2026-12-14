# 제출용 분석 데이터

분석 기준은 f757743과 로컬 인용 정정본 792c8cf다. 아래 경로는 Reward-EDA 기준이다. 새 분석 없이 기존 표와 분석 입력을 정리했다.

- [자료별 등록표](DATA_REGISTRY.csv)에는 출처, 원래 입력 파일, 표본, 변수, 코드, 결과표, 그림, 이용 조건과 복원 방법이 있다. X2와 Y1은 미사용 자료다. V1은 팀이 남긴 4편 10시점의 링크만 검증했다.
- [공개 파일 명세](metadata/PUBLIC_FILES.csv)에서 각 파일의 생성 단계와 행 수, SHA-256을 확인한다. [최종 157행](processed/FINAL_VERIFIED_RESULTS.csv)은 기존 분석 결과와 동일하다. 56개 그림은 [그림 목록](../enhancements/documentation/FIGURE_CATALOG.csv)에 있다. 데이터 ZIP만 받은 경우 코드와 그림 경로는 통합 프로젝트에서 열린다.

## 입력과 산출물

- [공개 분석](../run_public.py)은 [가격 입력 JSON 8개](game_economy/acnh/), game_economy/loans.csv의 단계별 금액, game_behavior의 Nishimura·ESA, cultural_neuroscience의 Kang, society의 공표 입력 3개, neuroscience의 NeuroVault 원본 집단 지도와 메타데이터를 이용한다. 입력의 관측 단위와 변수는 [등록표](DATA_REGISTRY.csv)의 G1·G3·C1·C2·N4·P1~P3·N3을 참조한다.
- G1은 Alexis Lours의 [ACNHAPI 원본 판본](https://github.com/alexislours/ACNHAPI/tree/6df0d7318a97ab8d0e4a5646bff57180fde1eec5)에서 품목 키와 변형별 가격·희귀도만 추린 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 가공 입력이다. price는 sell-price로 통일했다. 관측 단위는 품목 변형이며 8개 파일별 행 수와 해시는 [명세](metadata/PUBLIC_FILES.csv)에서 확인한다. 이 파일을 전체 원본 해시가 필요한 _private/data/raw/acnh에 넣지 않는다.
- 전체 분석의 실제 입력 위치는 [복원 명세](../code/inputs.json)와 [참조 영상 명세](../enhancements/neuroscience/references/templates.csv)를 따른다. 개인별 자료는 허용된 환경에서만 [복원](../README.md)한다. processed/01_game_items.csv는 품목당 한 행인 가공표, processed/FINAL_VERIFIED_RESULTS.csv는 검산용 결과표다. 두 파일 모두 공개 재계산의 입력에서 제외된다.

## 어떤 파일을 이용했나

|폴더|분석 입력과 제공 범위|
|---|---|
|game_economy · processed|ACNHAPI 8개 JSON의 가격·희귀도 5,605행과 기존 1,458품목 가공표, 대출 단계별 입력, 무 시세 104주 기반 규칙별 집계. 실제 거래 자료는 없다.|
|game_behavior|국가별 공표 집계, 설문 변수 대응표, 640명 설문 응답 분포와 상관. 개인 응답 제외|
|oxford|191,498세션에서 시작한 전처리 단계, 품질표, 시간 분포와 세 조건의 심리 상관. 원시 로그와 RDS는 로컬 보관|
|future_reward|61개국 점수·회귀·불확실성 집계. 소득과 응답 ID 제외|
|neuroscience|NeuroVault 790566 원본 집단 Z 지도, 좌표, ROI·선택 시간과 연결 분석의 집계. 개별 MRI·이벤트·결합표 제외|
|cultural_neuroscience · society|Kang 연구의 조건별 추정치와 PISA·SVO·사교육 공표 수치. 문헌 전문과 조사 응답 제외|
|video|기존 링크와 시각 기록만 제공. 국적이나 최초 행동을 판정하지 않음|
|metadata|표준 영상과 아틀라스의 원출처·검증 해시 및 공개 파일 명세|

**등급**　A는 원본 배포, B는 선별·가공본, C는 집계만, D는 공식 출처에서 개인이 복원, E는 로컬 전용이다. B/C/D처럼 여러 등급을 표시한 경우 파일별 실제 제공 범위는 공개 파일 명세가 기준이다. 등록표의 입력 경로는 공개 파일이라는 의미가 아니다.

## 원자료 복원과 무결성 확인

1. 프로젝트의 Reward-EDA에서 'python data/verify_data.py'를 실행하면 인터넷과 분석 실행 없이 제출 파일 58개를 검사한다. 'python data/verify_data.py --install-map'은 포함된 집단 지도만 기존 로컬 위치에 복사하며 기존 파일을 덮어쓰지 않는다.
2. 원자료가 있는 경우 기존 환경에서 'python code/restore_inputs.py --source "원본 Reward-EDA 디렉터리"'로 복원한다. 입력 경로는 _private/를 뺀 상대경로이며 실제 복원 위치는 _private/ 아래다. code/inputs.json에 15개 파일과 이벤트 묶음, 참조표의 해시가 있다. reference/와 enhancements/의 기존 경로를 바꾸지 않았다.
3. 없는 입력은 배포 조건을 확인하고 'python code/restore_inputs.py --download'로 공식 경로를 이용할 수 있다. 네트워크 전체 복원은 미검증이다. [옥스퍼드 저자 문서](https://digital-wellbeing.github.io/gametime/)의 [noa.zip](https://osf.io/fev95/)에서 formr.rds와 telem_data (since Sep 2020).txt를 확인한다. 파일 수령이 막히면 출처에서 직접 허가를 받아 해당 버전으로 배치한다.
4. [표준 영상 3종](metadata/templates.csv)은 file 열에 맞게 _private/atlas/에 놓는다. 초기 GIN 파일의 기관 인증서 검증에 제약이 있었으므로 해시 일치만으로 발급 주체를 보증하지 않는다. 건강표·개별 구조영상은 복원할 필요가 없다. 개인 자료를 공유 폴더에 넣지 않는다.

## 출처와 변경 내용

Alexis Lours의 [ACNHAPI](https://github.com/alexislours/ACNHAPI) 데이터는 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 조건으로 출처를 표시하고 가공했다. 파일 종류와 품목 키, 목록 순서, sell-price 또는 price, availability.rarity만 남겼다. 대사·설명·이미지는 제외했다. 무 가격 원본 및 완전한 시계열은 재배포하지 않는다. NeuroVault 790566은 [CC0 공개 집단 지도](https://neurovault.org/images/790566/)이며 양의 선택 대비 역치가 적용돼 있다. [Wyngaarden 등(2024)](https://doi.org/10.1093/scan/nsae033)과 OpenNeuro 데이터셋을 구분한다. 논문 공표값은 기존 전사와 요약만 재사용했고 개인 자료의 재배포 허가를 추정하지 않았다. [전체 출처](../enhancements/documentation/REFERENCES.md)와 DATA_REGISTRY.csv를 함께 참조한다.
