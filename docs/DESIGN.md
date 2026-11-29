# 설계와 빌드

## 고정된 요구사항

Sarasa Fixed J의 CJK 윤곽과 진행 폭을 유지한다. 영문과 CJK의 진행 폭 비율은 1:2이며, 추가 아이콘과 em dash는 1셀이다. 기본 한자에는 일본식 자형을 사용하고 코딩 연산자는 개별 문자로 표시한다. 기반 글꼴의 문자와 이체자 매핑을 유지하면서 Material Design Icons를 포함한 Nerd Fonts SymbolsOnly 매핑을 수용한다.

## 빌드 파이프라인

1. 버전과 SHA-256이 고정된 Sarasa와 Symbols Nerd Font Mono를 내려받는다.
2. Sarasa에서 윤곽·힌팅·가로 및 세로 메트릭이 같고 GDEF·GSUB·GPOS에서 동등하게 처리되는 글리프를 통합한다. 모든 Unicode cmap과 IVS, 조판에 필요한 글리프 및 합성 글리프의 구성 요소를 보존하고 미참조 글리프를 걷어낸다.
3. 전체 아이콘 통합에 필요한 슬롯을 계산한다. Symbols Nerd Font Mono의 신규 아이콘과 보정한 Powerline 아이콘의 윤곽을 fontTools로 추가한다. 보정 대상으로 지정된 Powerline 코드 포인트는 새 글리프에 연결하고, 기존 글리프를 참조하는 조판 테이블과 합성 윤곽은 보존한다.
4. 단순 글리프의 `OVERLAP_SIMPLE` 표시가 있으면 `glyf`의 첫 플래그에만 둔다. OpenType name 테이블에 Munsa Mono 패밀리명과 Munsa의 저작권 및 예약 글꼴 이름을 기록한다. TTF에 넣는 OFL 고지와 배포 ZIP의 `LICENSES/OFL.txt`에는 같은 텍스트를 사용한다. [OpenType glyf 사양](https://learn.microsoft.com/en-us/typography/opentype/spec/glyf)
5. 후보 TTF의 플래그 위치를 검사하고, 같은 위치 보정을 적용한 원본과 후보의 글리프, IVS, 가로·세로 메트릭, 전역 힌팅 테이블을 대조한다. 디자인을 변경한 아이콘은 지정한 윤곽·메트릭과 대조한다. 통합 후 GDEF·GSUB·GPOS가 글리프 정리 직후와 같은지 확인하고 HarfBuzz로 코딩 연산자와 가로·세로 조판 샘플을 검사한다.
6. 검증을 통과한 스타일별 TTF를 `dist/`에 둔다. 원본 아카이브, 추출한 입력, 임시 빌드, 개발용 TTF는 Git에서 제외한다.

공개 버전은 빌드 설정의 `version`으로 관리하고 ZIP 매니페스트와 `name` ID 3에 기록한다. 설치 도구가 비교하는 내부 리비전은 `font_revision`에서 읽어 `head.fontRevision`과 `name` ID 5에 기록한다. Windows WPF도 숫자로 해석할 수 있도록 ID 5는 `Version 34.091`과 같은 형태를 사용한다. `0.0.2`의 리비전 `34.091`은 `0.0.1`이 계승한 리비전 `34.090087890625`보다 크다. 이후 릴리스에서도 내부 리비전을 높인다. [OpenType 버전 문자열 사양](https://learn.microsoft.com/en-us/typography/opentype/spec/name#name-ids)

## 아이콘 메트릭

SymbolsOnly 배포판의 PUA 및 IEC 전원 기호 매핑이 전체 아이콘 집합의 기준이다. 추가 아이콘의 진행 폭은 반각 1셀이다. 일반 아이콘은 종횡비를 유지하면서 셀 폭과 글줄 높이에 맞추고 가운데 배치한다. 문서 아이콘 `U+F0219`와 모래시계 `U+F252`에는 인접 문자와의 간격을 위해 양쪽에 셀 폭의 5%씩 여백을 둔다. 시계 `U+F43A`는 양쪽에 7%씩 여백을 두고, 작은 크기에서 테두리와 바늘이 뚜렷하게 보이도록 각각의 윤곽을 보정한다.

Powerline 구분자와 진행률 막대 조각은 공급 글꼴의 좌우 배치와 인접 셀 연결을 유지하도록 별도 변환한다. 공급 글꼴에서 글줄 위나 아래로 넘는 윤곽은 픽셀 반올림을 고려해 해당 경계에서 약 1/128 em 안쪽에 맞춘다. 가로 돌출 허용치는 반각 셀 폭의 1/16을 내림한 값이다. `U+EC03`은 공급 글꼴에서 이름이 `cod-blank`이고 윤곽이 비어 있음을 확인한 뒤 빈 아이콘으로 유지한다.

작은 크기에서 흐릿했던 아이콘 20개는 아이콘별로 획을 보강하거나 워드마크 높이를 조정한다. 획 보정에는 FreeType을 사용한다. 보정 후에도 진행 폭은 한 셀이며, 좌우에 셀 폭의 최소 2%씩 여백을 확보한다. Powerline 상태 아이콘 `U+E0A0`과 `U+E0A2`는 양쪽에 최소 5%의 여백을 확보한다. 대각선 구분자 `U+E0B9`, `U+E0BB`, `U+E0BD`, `U+E0BF`는 기존 가로 돌출과 셀 경계의 접합점을 유지하고 글줄을 벗어났던 꼭짓점만 조정한다.

Oracle(`U+E859`)과 DHL(`U+EF40`)은 워드마크의 윤곽 구성과 가로 배치를 유지하면서 높이를 각각 0.210 em과 0.175 em으로 조정한다. 두 아이콘의 높이 차이는 작은 크기에서 윤곽을 구분하는 데 도움이 된다. 한 셀 안의 로고 글자 자체는 작은 터미널 크기에서 읽기 어렵다.

## 로컬 검수 ZIP

네 가지 스타일을 빌드한 뒤 `python scripts/package_preview.py`를 실행한다. 출력 경로는 `dist/munsamono-<version>-preview.zip`이며, 버전은 빌드 설정에서 읽는다. 패키징은 네 TTF를 다시 검증하고 설치 안내, 라이선스 자료, 시험 예문, 지원 문자 목록과 SHA-256 목록을 묶는다. 같은 입력과 압축 환경에서 동일한 바이트의 ZIP을 생성한다. [빌드 설정](../config/project.json)

## 검증 한계

IVS 검사는 기본·비기본 매핑의 구분과 대상 자형을 비교한다. TrueType 세로 원점은 `glyf`의 상단 경계와 `vmtx`의 상단 여백으로 결정된다. HarfBuzz 검사는 대표 문자열을 다루며, 앱에서의 조판·힌팅·Powerline 접합부는 렌더링으로 확인한다. [OpenType vmtx 사양](https://learn.microsoft.com/en-us/typography/opentype/spec/vmtx#vertical-origin-and-advance-height) · [앱 검수 범위와 제한](PREVIEW.md#앱-검수-범위)

고정 입력을 갱신해 글리프 수가 TrueType 한도인 65,535개를 초과하면 빌드를 중단한다.
