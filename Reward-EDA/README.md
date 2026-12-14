# 한국인은 왜 힐링 게임에서도 열심히 살까?

탐색적데이터분석 · 3조 물음표 · [연구 질문과 결론](../README.md)

## 결과부터 확인하기

1. [자료 등록표](data/DATA_REGISTRY.csv)에서 주제 ID를 찾는다. 원입력·표본·사용 변수·코드·제출 경로·이용 조건을 함께 적었다.
2. [최종 결과 157행](data/processed/FINAL_VERIFIED_RESULTS.csv)에서 같은 ID의 분모·추정값·구간·전처리를 확인한다. 프로젝트 바로 아래의 FINAL_VERIFIED_RESULTS.csv는 기본판 107행이다.
3. [그림 목록](enhancements/documentation/FIGURE_CATALOG.csv)에서 PNG 경로와 계산 방법을 확인한다. 권장 56종은 기본 35종의 고해상도 v2와 신규 21종이다. PNG·SVG·PDF는 같은 그림의 세 형식이다.

## 설치 및 실행 순서

모든 상대경로는 이 문서가 있는 Reward-EDA 기준이다. 배포받은 안전한 제출 사본에서 실행한다. Windows Python 3.12.14와 맑은 고딕을 사용했다. 일반 모드에서 실행하며 -O 옵션을 쓰지 않는다. 결과는 실행 경로에서 갱신되므로 제출 사본과 실습 폴더를 구분한다.

### 공개본만 있을 때

아래 검사는 Python 표준 라이브러리로 공개 명세 58개 파일의 해시를 확인한다. 분석을 실행하지 않는다.

~~~powershell
python data/verify_data.py
~~~

아래 환경 설치 후에는 공개 데이터로 다음 명령을 실행할 수 있다.

~~~powershell
.\.venv\Scripts\python.exe run_public.py
~~~

[공개 분석](run_public.py)은 원래 code/run_local.py 중 입력이 공개된 부분을 같은 계산식으로 실행한다. 입력 17개만 해시로 검사한다. 가격·희귀도, 대출 누적액, 국가별 공표 지표, 집단 통계지도 최대점과 복셀 수 등을 다시 계산한다. 출력은 `_private/public_rerun/` 아래 CSV 12개, PNG 13개, metrics.json이다. 이전 결과표·그림과 개인 자료를 읽지 않는다. 무 시세 모의 계산·개인 설문·접속 로그·미래 보상 회귀·개별 RT/ROI 연결과 뇌 아틀라스 처리는 아래 전체 경로에 해당한다.

제출본에는 집단 지도 원본, 공표 입력표, 게임 가격 필드, 집계표와 그림이 있다. [단계별 공개 범위](data/README.md)를 참고한다. 환경 설치 후 python enhancements/collect.py는 저장된 기본 결과와 보완 표만 읽어 157행과 등록표를 다시 조립할 수 있다. 이 명령은 결과 CSV를 다시 쓰며 원자료 통계 검산을 대체하지 않는다.

### 전체 재현 환경

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r enhancements/requirements.txt
~~~

requirements.txt는 기본 의존성, requirements-lock.txt는 기존 Windows 고정 환경이다. enhancements/requirements.txt가 고정 목록과 SciPy·NiBabel을 함께 설치한다. 아래 명령은 모두 같은 가상환경을 사용한다.

### 실제 사용 입력 복원

전체 실행은 새로 압축을 푼 **실습 사본**에서 진행한다. 원본 폴더는 읽기 전용 입력으로 사용한다. 기존 파일과 해시가 다르면 진행을 중지한다. 제출본 자체에서 전체 분석을 실행하면 저장된 그림·표가 갱신될 수 있다.

허가받은 원본 트리가 있을 때 예시 경로를 교체한다. 기존 15개 입력은 [inputs.json](code/inputs.json)의 hashes에 있는 상대경로와 일치해야 한다. 목적지는 _private/다. 공개 data/를 원본 트리로 지정하면 안 된다.

~~~powershell
.\.venv\Scripts\python.exe data/verify_data.py --install-map
.\.venv\Scripts\python.exe code/restore_inputs.py --source "D:\원본경로\Reward-EDA"
~~~

첫 명령은 제출된 집단 지도만 원래 위치로 복원한다. 로컬 원본이 없다면 출처의 이용 조건을 확인한 후 두 번째 명령 대신 아래를 사용한다. 원격 전체 복원은 미확인이다.

~~~powershell
.\.venv\Scripts\python.exe code/restore_inputs.py --download
~~~

- 실제 원자료 폴더 또는 그 상위에 있는 Reward-EDA 폴더를 --source로 지정한다. 원본에 atlas/가 있으면 명세의 세 파일을 검증해 함께 복원한다. 집단 지도 누락 시 제출된 동일 해시 지도도 사용한다. 아이템 8개 JSON, 무 시세, 640명 개인 설문, 옥스퍼드 로그와 RDS, 61개국 개별 응답, 저자 ROI 표와 지도, OpenNeuro 두 과제 이벤트 118개가 기본 입력이다. 대출·논문 집계·영상 기록과 변수표는 reference/에서 읽는다.
- [옥스퍼드 배포본](https://osf.io/fev95/)의 formr.rds와 telem_data (since Sep 2020).txt는 원자료다. [제출용 옥스퍼드 표](data/oxford/)는 전처리 후 요약이다. 기존 OSF 및 NeuroVault 직접 다운로드에 실패한 사례가 있다. 복원 중 해시 오류가 나면 확인된 판본으로 교체한다.
- 새 지도에 필요한 [세 참조 파일](enhancements/neuroscience/references/templates.csv)은 _private/atlas/에 지정 파일명으로 둔다. 파일이 없으면 maps.py가 HTTPS 요청과 해시 검사를 수행한다. GIN 초도 자료의 인증서 확인에 제약이 있어 기관 제공본을 확인해야 한다. 개인 MRI·건강표는 입력에 필요하지 않다.

### 실행 경로 선택

복원 후 기본 분석과 보완 그림 56종을 한 번에 만들려면 다음 한 줄을 사용한다.

~~~powershell
.\.venv\Scripts\python.exe enhancements/run_enhancements.py --all
~~~

분리 실행할 때만 다음 두 줄을 사용한다. 첫 줄은 기본 분석과 그림 35종까지다. 첫 줄을 이미 완료한 경우 두 번째 줄만 실행한다.

~~~powershell
.\.venv\Scripts\python.exe run_all.py
.\.venv\Scripts\python.exe enhancements/run_enhancements.py
~~~

기본 분석 이후 보완 그림 21종만 필요할 때는 두 번째 줄 끝에 --skip-baseline-render를 붙인다. 기본 35종의 고해상도 재출력을 생략한다. --all은 --source 또는 --download를 전달하지 않는다. 새 환경에서는 입력 복원이 먼저다.

## 코드별 입력과 출력

아래 P는 _private/, N은 enhancements/neuroscience/, V는 enhancements/visualization/을 가리킨다. P 아래에는 개인별 표가 있을 수 있어 제출하지 않는다.

|실행 파일|사용 입력과 처리|CSV·그림 또는 로그 저장 위치|
|---|---|---|
|data/verify_data.py|공개 파일 명세와 해시|기본은 화면 확인만. --install-map 사용 시 P/data/raw/brain/map_790566.nii.gz|
|code/restore_inputs.py|원본 트리 또는 공식 출처, reference/와 inputs.json|P/data/raw/ 등 원경로와 country_discount.csv. 그림 없음|
|run_all.py|복원 → run_local → extension → future → verify|P/logs/run.json 및 모듈 로그. 아래 기본 4단계 결과|
|code/run_local.py|경제, 설문, 보상 실험·지도, 국가 및 사회 통계|P/rerun/processed/, tables/, graphs/와 metrics.json. 기본 24장|
|code/extension.py|미국 로그와 설문, 640명 빈도 보정, 국가별 회귀|P/results/extension/ CSV·PNG 4장, P/rerun/extension/ 개인표|
|code/future.py|61개국 개별 시간할인 점수|P/results/future_reward_advanced/ CSV 8개·PNG 6장|
|code/verify.py|앞선 결과, 개별 입력, 등록표, reference/video.csv|FINAL_VERIFIED_RESULTS.csv 107행, P/results/future_reward_country_summary.csv와 P/rerun/video.png. graphs/의 basic 24·extension 4·future 6·video 1로 복사|
|analysis.ipynb|run_all.py를 호출|기본 분석과 같은 출력. 입력 복원 필요|
|enhancements/run_enhancements.py|옵션에 따라 기본 실행 및 아래 보완 모듈 호출|P/enhanced_local/logs/status.json과 모듈 로그|
|N/code/shared.py|글꼴·경로·그림 저장·상관 함수|공통 모듈. 단독 결과 없음|
|N/code/maps.py|집단 지도·메타데이터·T1·AAL3·VS 시드|N/tables/geometry.json, anatomy.csv, atlas_overlap.csv, N/references/templates.csv 및 N/figures/anatomy 2·fmri 6|
|N/code/paired.py|개인별 이벤트·저자 ROI|N/tables/paired.csv, brain_behavior.csv 및 N/figures/reaction_time, roi, brain_behavior 각 1장. P/enhanced_local/에 개인표와 그림 3종 별도|
|N/code/models.py|실험·문헌 정보, P/rerun/tables/25_kang_published_vmpfc.csv|N/figures/reward_system, experiment, cultural_neuroscience 각 1장. CSV 없음|
|V/code/analysis.py|옥스퍼드 원자료와 기존 설문·심화표|V/tables/flow, play_hours, play_deciles, success_happiness CSV와 V/figures/ 4종|
|V/code/context.py|품목·대출·주별 표, 원시 호가와 국가별 결과|V/tables/item_quartiles, turnip_scenarios, country_summaries CSV와 V/figures/ 3종|
|V/code/baseline.py|임시 폴더에서 기본 모듈 재호출, 107행 대조|V/figures/baseline_v2/ 35종. 원래 입력이 필요함|
|enhancements/collect.py|기본 107행과 N·V의 기존 표|enhancements/documentation/FINAL_VERIFIED_RESULTS.csv 157행과 FINAL_DATA_REGISTRY.csv. data/processed/의 제출 사본은 자동 갱신되지 않음|
|enhancements/analysis_enhanced.ipynb|기본 실행 후 보완 런처에 --skip-baseline-render 전달|N·V의 신규 그림 21종과 표, 최종 157행. v2 35종 생략|

**검증 범위**　이전 로컬 검증에서는 입력 복원 후 통합 런처 8단계와 두 노트북의 코드 셀이 정상 종료됐다. 이번 제출 점검에서는 코드·출력 파일·기존 로그만 확인했다. 새 컴퓨터의 온라인 전체 실행은 검증하지 않았다.

## 뇌과학 자료를 읽는 순서

1. [해부 위치 2장](enhancements/neuroscience/figures/anatomy/)에서 측좌핵은 복측선조체의 일부임을 확인한다. 연구용 VS 시드와 해부 라벨은 다르다. [아틀라스 비교](data/neuroscience/atlas_overlap.csv)와 [표준 좌표](data/neuroscience/geometry.json)를 함께 본다.
2. [보상 학습 개념도](enhancements/neuroscience/figures/reward_system/)는 문헌에 근거한 설명이다. 도파민 분비를 측정하지 않았다. [실험 절차](enhancements/neuroscience/figures/experiment/)에서 두 문 또는 얼굴을 고르는 단계와 결과를 받는 단계를 구별한다.
3. [선택 단계 집단 지도](enhancements/neuroscience/figures/fmri/)는 사회 선택과 금전 선택을 각각 기준선과 비교한 차이의 양의 역치 지도다. 시상·관상·축상면, 통합도, Glass Brain, 여러 높이의 단면이 있다. 최대 Z=9.887은 오른쪽 편도체·해마 경계 부근이다.
4. [반응시간](enhancements/neuroscience/figures/reaction_time/)은 선택 시점의 개인별 중앙값을 비교한다. [ROI](enhancements/neuroscience/figures/roi/)는 피드백 관련 저자 요약 통계다. [공통 44명](enhancements/neuroscience/figures/brain_behavior/)의 두 차이 사이에 뚜렷한 상관을 찾지 못했다. ρ의 95% 구간은 −0.309~0.293이다.
5. [문화 비교](enhancements/neuroscience/figures/cultural_neuroscience/)는 Kang 등 연구의 여성 각 11명 자료를 재표현했다. [Kim 등](https://doi.org/10.1098/rstb.2011.0292)의 지연 선택 실험은 별도 표본이다. 원시 fMRI 전체를 전처리하거나 게임 이용 중 뇌를 촬영하지 않았다.

[참고문헌과 영상 고지](enhancements/documentation/REFERENCES.md) · [자료별 라이선스](data/DATA_REGISTRY.csv)
