# 연구 근거와 참고자료

[분석별 등록표](REFERENCE_REGISTRY.csv) · [저작권 및 판본](LICENSES.md) · [실제 입력과 코드](../Reward-EDA/data/DATA_REGISTRY.csv)

분석 ID로 원자료와 연결한다. 논문에 보고된 결과와 팀이 계산한 수치는 구분했다. 게임 행동·시간 할인·뇌영상은 서로 다른 표본이다. 논문은 첫 저자 중심으로 표시하며 전체 저자와 정식 서지는 원문을 따른다.

## [Game-Economy](Game-Economy/)

|자료|주요 내용|이번 연구에서의 활용|
|---|---|---|
|[G1 · ACNHAPI](https://github.com/alexislours/ACNHAPI)<br>Alexis Lours (미상) · 공식 자료|게임 품목별 가격·희귀도|G1 · 8개 JSON에서 품목별 가격 계산|
|[G2 · stevedata / turnips](https://cran.r-project.org/package=stevedata)<br>Steven V. Miller (미상) · 공식 자료|한 섬의 무 매입·매도 시세|G2 · 완전 관찰 주와 매도 규칙 모의 계산|
|[G3 · Home loan](https://nookipedia.com/wiki/Home_loan#In_New_Horizons)<br>Nookipedia contributors (미상) · 공식 자료|주택 확장 단계별 대출액|G3 · 단계별 누적액 계산. 상환 시점은 관측하지 않음|

## [Game-Psychology](Game-Psychology/)

|자료|주요 내용|이번 연구에서의 활용|
|---|---|---|
|[C1 · 国民文化とCOVID-19 の流行がゲームモチベーションに与える影響](https://www.jstage.jst.go.jp/article/digrajproc/13/0/13_70/_article/-char/ja/) · [PDF](Game-Psychology/C1-Nishimura-2023.pdf)<br>西村明美 (2023) · 日本デジタルゲーム学会 第13回年次大会 予稿集|문화·팬데믹과 게임 동기|C1 · 국가별 표본·제약 평균과 동기 그림 근삿값 대조|
|[S1 · A Multinational Data Set of Game Players’ Behaviors in a Virtual World and Environmental Perceptions](https://osf.io/tbwpf/) · [PDF](Game-Psychology/S1-Vuong-2021.pdf)<br>Quan-Hoang Vuong et al. (2021) · Data Intelligence|게임 행동 및 환경 인식 조사 설계|S1 · 640명 설문 문항과 출처 확인. 응답은 ScienceDB에서 확보|
|[S1data · ScienceDB · 640명 설문](https://doi.org/10.11922/sciencedb.j00104.00098)<br>Vuong et al. (2021) · 공식 자료|설문 원자료|S1 · 목표·재미·즐거움 및 빈도 통제|
|[H1 · Virtual tree, real impact: how simulated worlds associate with the perception of limited resources](https://doi.org/10.1057/s41599-022-01225-1) · [PDF](Game-Psychology/H1-Ho-2022.pdf)<br>Manh-Toan Ho et al. (2022) · Humanities and Social Sciences Communications|가상 세계와 자원 인식|로컬 640명 관련 배경문헌. S1 데이터 논문과 구별하며 별도 표본으로 더하지 않음|
|[C2 · Power of Play 2025](https://www.theesa.com/wp-content/uploads/2025/09/PoP-2025-v10-web-spreads.pdf)<br>ESA / AudienceNet (2025) · 공식 자료|일반 게임 인식 조사|C2 · 48–49쪽 한국과 글로벌 공표 비율 비교|
|[K1 · 게임 기반 메타버스의 사용자 흥미 요인 연구 : <동물의 숲> 사용자 커뮤니티의 토픽 분석을 중심으로](https://doi.org/10.22156/CS4SMB.2021.11.10.001)<br>안진경·곽찬희 (2021) · 융합정보논문지|커뮤니티 주제와 흥미 요인|로컬 선행연구 보관본. 최종 계산에 직접 사용한 기록 미확인|
|[K2 · LDA와 Word2Vec을 활용한 「동물의 숲: 뉴 호라이즌스」 리뷰 분석: 힐링 게임 인식에 대한 연구](https://doi.org/10.22819/kscg.2025.38.2.001)<br>조범준·길태숙 (2025) · 컴퓨터게임및콘텐츠논문지|리뷰와 힐링 인식|로컬 선행연구 보관본. 최종 계산에 직접 사용한 기록 미확인|
|[K3 · A Study on the User Experiences of the Animal Crossing](https://doi.org/10.9708/jksci.2022.27.02.071)<br>Yeon-Ji Joo, Hyun-Woong Kang, Bo-A Rhee (2022) · 한국컴퓨터정보학회논문지|게임 이용자 경험|로컬 선행연구 보관본. 최종 계산에 직접 사용한 기록 미확인|

## [Oxford-Research](Oxford-Research/)

|자료|주요 내용|이번 연구에서의 활용|
|---|---|---|
|[O1 · Video game play is positively correlated with well-being](https://doi.org/10.1098/rsos.202049) · [PDF](Oxford-Research/O1-Johannes-2021.pdf)<br>Niklas Johannes, Matti Vuorre, Andrew K. Przybylski (2021) · Royal Society Open Science|실제 플레이 시간과 안녕감의 관련성|O1 · 설문 전 14일 플레이 로그와 설문 연결. 2022년 후속 연구와 구별|
|[Odata · noa.zip · gametime](https://osf.io/fev95/)<br>Johannes et al. (2021) · 공식 자료|Nintendo 텔레메트리와 설문|O1 · formr.rds 및 telem_data 연결|

## [Behavioral-Economics](Behavioral-Economics/)

|자료|주요 내용|이번 연구에서의 활용|
|---|---|---|
|[D1 · The globalizability of temporal discounting](https://doi.org/10.1038/s41562-022-01392-w) · [PDF](Behavioral-Economics/D1-Ruggeri-2022.pdf)<br>Ruggeri et al. (2022) · Nature Human Behaviour|시간 할인 선택의 국가별 분포|D1 · 유효 점수·거주국과 소득 순위 등을 이용한 비교 및 회귀|
|[Ddata · Temporal discounting · OSF](https://osf.io/njd62/)<br>Ruggeri et al. (2022) · 공식 자료|다국가 응답 자료|D1 · 61개국 개인 응답에서 국가별 요약 재계산|

## [Neuroscience](Neuroscience/)

|자료|주요 내용|이번 연구에서의 활용|
|---|---|---|
|[N5 · Corticostriatal responses to social reward are linked to trait reward sensitivity and subclinical substance use in young adults](https://pmc.ncbi.nlm.nih.gov/articles/PMC11182064/) · [PDF](Neuroscience/N5-Wyngaarden-2024.pdf)<br>Wyngaarden et al. (2024) · Social Cognitive and Affective Neuroscience|사회적·금전적 보상 과제와 선조체 반응|N1·N2·N3 과제 해석. N5의 반응시간과 ROI 차이 연결은 팀의 추가 분석|
|[N1 · OpenNeuro ds004920 v1.1.3](https://doi.org/10.18112/openneuro.ds004920.v1.1.3)<br>David V. Smith et al. (미상) · 공식 자료|보상 과제 이벤트|N1 · 두 과제 반응시간 대응 비교|
|[N2 · istart-socdoors](https://github.com/DVS-Lab/istart-socdoors)<br>DVS-Lab (미상) · 공식 자료|저자 ROI 표|N2 · 피드백 단계 복측선조체 반응 비교|
|[N3 · NeuroVault 790566](https://neurovault.org/images/790566/)<br>Wyngaarden et al. (미상) · 공식 자료|사회 선택 대비 금전 선택 집단 Z지도|N3 · 최대점과 역치 통과 복셀 확인|
|[A3 · seed-VS_thr5](https://raw.githubusercontent.com/DVS-Lab/istart-socdoors/fe3a4096a8d14b619e155f1844529bbe3baa80f6/derivatives/neurovault/Fig-2_ROIs/seed-VS_thr5.nii.gz)<br>DVS-Lab (미상) · 공식 자료|복측선조체 시드|A3 · 집단 지도와 공간 교집합 확인|
|[A1 · Automated anatomical labelling atlas 3](https://doi.org/10.1016/j.neuroimage.2019.116189)<br>Rolls et al. (2020) · NeuroImage|AAL3 뇌 영역 라벨|A1 · 해부학적 좌표 해석 참고. 실제 입력은 GIN 배포본|
|[Atlas · AAL3v2](https://www.gin.cnrs.fr/en/tools/aal/)<br>GIN (미상) · 공식 자료|표준 공간 해부학 아틀라스|A1 · 영역 이름과 좌표 대조|
|[A2 · ICBM152 nonlinear 2009a](https://www.bic.mni.mcgill.ca/ServicesAtlases/ICBM152NLin2009)<br>MNI / McGill University (미상) · 공식 자료|표준 T1 참조 영상|A2 · 공간 정렬과 배경 범위 확인|
|[F1 · Unbiased average age-appropriate atlases for pediatric studies](https://doi.org/10.1016/j.neuroimage.2010.07.033)<br>Fonov V, Evans AC, Botteron K, Almli CR, McKinstry RC, Collins DL, Brain Development Cooperative Group. (2011) · Neuroimage|표준 영상 제작·분할 방법|A2 · 기존 MNI 권장 인용. 개별 연구 표본은 사용하지 않음|
|[F2 · Unbiased nonlinear average age-appropriate brain templates from birth to adulthood](https://doi.org/10.1016/S1053-8119(09)70884-5)<br>Fonov et al. (2009) · NeuroImage|표준 영상 제작·분할 방법|A2 · 기존 MNI 권장 인용. 개별 연구 표본은 사용하지 않음|
|[F3 · ANIMAL+INSECT: Improved Cortical Structure Segmentation](https://doi.org/10.1007/3-540-48714-X_16)<br>D. Louis Collins et al. (1999) · MICCAI 1999|표준 영상 제작·분할 방법|A2 · 기존 MNI 권장 인용. 개별 연구 표본은 사용하지 않음|
|[X1 · MNI152NLin6Asym](https://www.templateflow.org/templates/MNI152NLin6Asym/)<br>TemplateFlow (미상) · 공식 자료|공간 템플릿|기존 공간 검산용. 최종 배경은 A2|

## [Cultural-Neuroscience](Cultural-Neuroscience/)

|자료|주요 내용|이번 연구에서의 활용|
|---|---|---|
|[N4 · Neural Evidence for Individual and Cultural Variability in the Social Comparison Effect](https://doi.org/10.1523/JNEUROSCI.5084-12.2013)<br>Kang et al. (2013) · The Journal of Neuroscience|사회 비교 효과의 개인차와 문화 맥락|N4 · 한국과 미국의 공표 vmPFC 반응 대조. 게임 참여자와 별도 표본|
|[X3 · The neural basis of cultural differences in delay discounting](https://doi.org/10.1098/rstb.2011.0292)<br>Kim B, Sung YS, McClure SM. (2012) · Philos Trans R Soc Lond B Biol Sci|지연 할인과 문화 차이|X3 · 보상 선택 해석을 위한 문헌 검토만 수행|

## [Social-Statistics](Social-Statistics/)

|자료|주요 내용|이번 연구에서의 활용|
|---|---|---|
|[P1 · PISA Data](https://www.oecd.org/en/about/programmes/pisa/pisa-data.html)<br>OECD (2018·2022) · 공식 자료|학교의 협력·경쟁 인식|P1 · 한국·OECD 공표 비율 비교|
|[P2 · Social Value Orientation and Endorsement of Horizontal and Vertical Individualism and Collectivism: An Exploratory Study Comparing Individuals From North America and South Korea](https://doi.org/10.3389/fpsyg.2018.02262) · [PDF](Social-Statistics/P2-Moon-2018.pdf)<br>Moon C, Travaglino GA, Uskul AK. (2018) · Front Psychol|사회적 가치 지향과 개인주의·집단주의|P2 · 모집 인원 및 유형별 인원에서 비율 재계산|
|[P3 · 초중고 사교육비 조사](https://mods.go.kr/menu.es?mid=a10706000000)<br>국가데이터처·교육부 (2024·2025 조사) · 공식 자료|사교육 참여와 지출|P3 · 공표 수치의 연도별 변화|

## [YouTube-API](YouTube-API/)

|자료|주요 내용|이번 연구에서의 활용|
|---|---|---|
|[YT0 · YouTube Data API v3](https://developers.google.com/youtube/v3/docs)<br>Google / YouTube (수시 개정) · 공식 자료|검색 및 댓글 요청 구조|YouTube-EDA · 수집 코드 검토|
|[YT1 · API Services Terms of Service](https://developers.google.com/youtube/terms/api-services-terms-of-service)<br>Google / YouTube (수시 개정) · 공식 자료|이용약관|YouTube-EDA · 공개 범위 판단. API 원자료 제외|
|[YT2 · Developer Policies](https://developers.google.com/youtube/terms/developer-policies)<br>Google / YouTube (수시 개정) · 공식 자료|API 데이터 보관 및 집계 제한|YouTube-EDA · 공개 범위 판단. API 원자료 제외|
|[YT3 · Derived Metrics](https://developers.google.com/youtube/terms/derived-metrics-policy)<br>Google / YouTube (수시 개정) · 공식 자료|파생 지표 승인 조건|YouTube-EDA · 공개 범위 판단. API 원자료 제외|
