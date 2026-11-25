# 설계 및 개발 단계

## 고정된 요구사항

Sarasa Fixed J 원본의 기존 CJK 윤곽 및 진행 폭을 유지한다. Pretendard/Harena식 확대는 하지 않는다. 영문과 CJK의 진행 폭 비율은 1:2, 추가 아이콘은 1셀을 목표로 한다. 일본식 기본 한자 자형, 코딩 리가처 제외 및 반각 em dash를 유지한다. Material Design 전체를 포함하는 Nerd Fonts 지원을 목표로 하되 문자 지원 범위를 희생하는 결정을 자동화하지 않는다.

## 빌드 파이프라인

1. 버전과 SHA-256이 고정된 Sarasa와 Symbols Nerd Font Mono를 내려받는다.
2. Sarasa에서 윤곽·힌팅·가로 및 세로 메트릭이 같고 GDEF·GSUB·GPOS에서 동등하게 처리되는 글리프를 통합한다. 모든 Unicode cmap과 IVS, 조판에 필요한 글리프 및 합성 글리프의 구성 요소를 보존하고 미참조 글리프를 걷어낸다.
3. 전체 아이콘 추가에 필요한 슬롯을 계산한 뒤 Symbols Nerd Font Mono의 신규 아이콘 윤곽을 fontTools로 추가한다. 원본 코드포인트와 충돌하는 아이콘은 Sarasa의 자형을 유지한다.
4. 임시 패밀리 이름을 OpenType name 테이블에 적용하면서 원본 라이선스와 저작권 레코드를 보존한다.
5. 원본과 후보 TTF의 글리프, IVS, 가로·세로 메트릭, 전역 힌팅 테이블을 대조한다. 통합 후 GDEF·GSUB·GPOS가 글리프 정리 직후와 같은지 확인하고 HarfBuzz로 코딩 연산자와 가로·세로 조판 샘플을 검사한다.
6. 검증을 통과한 스타일별 TTF를 `dist/`에 둔다. 원본 아카이브, 추출한 입력, 임시 빌드, 개발용 TTF는 Git에서 제외한다.

## 아이콘 메트릭

SymbolsOnly 배포판의 PUA 및 IEC 전원 기호 매핑이 전체 아이콘 집합의 기준이다. 추가 아이콘의 진행 폭은 반각 1셀이다. 일반 아이콘은 종횡비를 유지하면서 셀 폭과 글줄 높이에 맞추고 가운데 배치한다. Powerline 구분자와 진행률 막대 조각은 공급 글꼴의 좌우 배치와 인접 셀 연결을 유지하도록 별도 변환한다. 해당 범위의 가로 돌출 허용치는 반각 셀 폭의 1/16을 내림한 값이다. `U+EC03`은 공급 글꼴에서 이름이 `cod-blank`이고 윤곽이 비어 있음을 확인한 뒤 빈 아이콘으로 유지한다.

## 아직 결정하지 않은 것

- 글꼴 최종 이름과 코드 라이선스
- 최종 지원 굵기와 시각적 자간
- Windows Terminal, VS Code, Chrome, 메모장의 렌더링과 라이선스 번들
- 배포용 TTF 릴리스 자동화

## 검증 한계

IVS 검사는 기본·비기본 매핑 구분과 대상 자형까지 비교한다. TrueType 세로 원점은 `glyf`의 상단 경계와 `vmtx`의 상단 여백으로 결정된다. HarfBuzz 검사는 대표 문자열을 다루며 실제 애플리케이션의 조판, 힌팅과 Powerline 접합부는 렌더링으로 확인해야 한다. [OpenType vmtx 사양](https://learn.microsoft.com/en-us/typography/opentype/spec/vmtx#vertical-origin-and-advance-height)

한글·한자·가나·IVS의 원본 지원 범위를 유지한다. 향후 고정 입력을 갱신해 글리프 수가 한도를 초과하면 빌드를 실패 처리한다.
