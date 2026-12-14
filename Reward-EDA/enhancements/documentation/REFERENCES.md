# 출처와 이용 안내

[데이터 등록표](FINAL_DATA_REGISTRY.csv)에 출처별 공식 주소, 표본 단위, 처리, 재사용 범위와 미확인 사항을 넣었다. [그림 목록](FIGURE_CATALOG.csv)에는 파일별 출처가 있다. 자료별 이용 조건이 다르며 원자료 전체에 공통 공개 허가를 부여하지 않는다.

- [ACNHAPI](https://github.com/alexislours/ACNHAPI) Alexis Lours, 데이터 CC BY 4.0. 변형을 품목으로 합쳐 가격을 요약했다. Nintendo의 게임 미디어를 포함하지 않는다. [Miller, stevedata](https://cran.r-project.org/package=stevedata)의 관측 가격을 주 단위로 묶고 가상 매도 규칙을 적용했다. 대출 출처는 G3, 영상 원 링크는 reference/video.csv다.
- [Vuong 등 이용자 설문](https://doi.org/10.11922/sciencedb.j00104.00098)에서 열을 선택해 빈도 방향을 통일했다. [Johannes 등](https://doi.org/10.1098/rsos.202049)의 [OSF](https://osf.io/cjd6z/) 자료에서 세션을 정리하고 설문과 연결한 뒤 요약했다. [Ruggeri 등](https://doi.org/10.1038/s41562-022-01392-w)의 [61개국 자료](https://osf.io/njd62/)는 통계만 수록했다. 국가 집계의 출처와 판독 한계는 C1, C2, P1~P3를 참조한다.
- [Wyngaarden 등](https://doi.org/10.1093/scan/nsae033), [OpenNeuro ds004920 v1.1.3](https://doi.org/10.18112/openneuro.ds004920.v1.1.3), [DVS-Lab](https://github.com/DVS-Lab/istart-socdoors), [NeuroVault 790566](https://neurovault.org/images/790566/). 선택 반응시간, 저자의 ROI 표와 시드, 집단 통계지도를 구분해 재가공했다. [Kim 등](https://doi.org/10.1098/rstb.2011.0292), [Kang 등](https://doi.org/10.1523/JNEUROSCI.5084-12.2013)은 논문 결과 인용이다.
- [Rolls 등, Automated anatomical labelling atlas 3](https://doi.org/10.1016/j.neuroimage.2019.116189), [GIN 설명서](https://www.gin.cnrs.fr/wp-content/uploads/AAL3_UserGuide_April2024.pdf). AAL3v2 배포본의 1 mm 라벨을 선택·재표본화해 표시했다. 원본 파일과 배포 프로그램은 포함하지 않았다. 공식 파일 경로와 계산 해시는 [templates.csv](../neuroscience/references/templates.csv)에 있다.
- 배경은 [MNI ICBM152 nonlinear 2009a](https://www.bic.mni.mcgill.ca/ServicesAtlases/ICBM152NLin2009)의 Nilearn 0.12.1 변환본에서 만든 절편과 윤곽이다. 아래 고지를 그림과 함께 유지한다.

Copyright (C) 1993–2004 Louis Collins, McConnell Brain Imaging Centre, Montreal Neurological Institute, McGill University.

MNI의 이용 조건은 위 저작권 표시를 모든 사본에 유지하도록 한다. 자료는 보증 없이 제공된다. [MNI 원문과 이용 조건](https://www.bic.mni.mcgill.ca/ServicesAtlases/ICBM152NLin2009) 및 권장 인용 문헌 [Fonov 등, 2011](https://doi.org/10.1016/j.neuroimage.2010.07.033), [Fonov 등, 2009](https://doi.org/10.1016/S1053-8119(09)70884-5), [Collins 등, 1999](https://doi.org/10.1007/3-540-48714-X_16)을 참조한다.


## 논문과 원자료 인용 구분

1. [Wyngaarden et al. (2024), Corticostriatal responses to social reward are linked to trait reward sensitivity and subclinical substance use in young adults](https://doi.org/10.1093/scan/nsae033). Social Cognitive and Affective Neuroscience, 19(1), nsae033. James B. Wyngaarden과 Camille R. Johnston이 공동 제1저자이고 인용 순서상 첫 저자는 Wyngaarden이다.
2. [OpenNeuro ds004920, v1.1.3](https://doi.org/10.18112/openneuro.ds004920.v1.1.3)의 [데이터셋 저자 목록](https://github.com/OpenNeuroDatasets/ds004920/blob/1.1.3/dataset_description.json)에서 David V. Smith가 첫 번째다. N1은 데이터셋, N2는 DVS-Lab 저자 표, N5는 연구팀의 결합 분석이다.
3. [Johannes, Vuorre & Przybylski (2021), Video game play is positively correlated with well-being](https://doi.org/10.1098/rsos.202049). Royal Society Open Science, 8, 202049. O1의 formr.rds 및 telem_data (since Sep 2020).txt는 [저자 분석 문서](https://digital-wellbeing.github.io/gametime/)가 연결한 [OSF noa.zip](https://osf.io/fev95/) 자료다. OSF 파일 메타데이터와 기존 복원 코드의 SHA-256이 일치한다. 별도 6주 연구 [Vuorre et al. (2022)](https://doi.org/10.1098/rsos.220411)는 이 분석의 입력 출처에서 제외했다.
