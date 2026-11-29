# 설계 및 개발 단계

## 고정된 요구사항

Sarasa Fixed J 원본의 기존 CJK 윤곽 및 진행 폭을 유지한다. Pretendard/Harena식 확대는 하지 않는다. 영문과 CJK의 진행 폭 비율은 1:2, 추가 아이콘은 1셀을 목표로 한다. 일본식 기본 한자 자형, 코딩 리가처 제외 및 반각 em dash를 유지한다. Material Design 전체를 포함하는 Nerd Fonts 지원을 목표로 하되 문자 지원 범위를 희생하는 결정을 자동화하지 않는다.

## 빌드 파이프라인

1. 버전과 SHA-256이 고정된 Sarasa와 Symbols Nerd Font Mono를 내려받는다.
2. Sarasa에서 윤곽·힌팅·가로 및 세로 메트릭이 같고 GDEF·GSUB·GPOS에서 동등하게 처리되는 글리프를 통합한다. 모든 Unicode cmap과 IVS, 조판에 필요한 글리프 및 합성 글리프의 구성 요소를 보존하고 미참조 글리프를 걷어낸다.
3. 전체 아이콘 통합에 필요한 슬롯을 계산한다. Symbols Nerd Font Mono의 신규 아이콘과 보정한 Powerline 아이콘의 윤곽을 fontTools로 추가한다. 보정 대상으로 지정된 Powerline 코드 포인트는 새 글리프에 연결하고, 기존 글리프를 참조하는 조판 테이블과 합성 윤곽은 보존한다.
4. 단순 글리프의 `OVERLAP_SIMPLE` 표시가 있으면 `glyf`의 첫 플래그에만 둔다. 패밀리 이름 Munsa Mono를 OpenType name 테이블에 적용하면서 원본 라이선스와 저작권 레코드를 보존한다. [OpenType glyf 사양](https://learn.microsoft.com/en-us/typography/opentype/spec/glyf)
5. 후보 TTF의 플래그 위치를 검사하고, 같은 위치 보정을 적용한 원본과 후보의 글리프, IVS, 가로·세로 메트릭, 전역 힌팅 테이블을 대조한다. 디자인을 변경한 아이콘은 지정한 윤곽·메트릭과 대조한다. 통합 후 GDEF·GSUB·GPOS가 글리프 정리 직후와 같은지 확인하고 HarfBuzz로 코딩 연산자와 가로·세로 조판 샘플을 검사한다.
6. 검증을 통과한 스타일별 TTF를 `dist/`에 둔다. 원본 아카이브, 추출한 입력, 임시 빌드, 개발용 TTF는 Git에서 제외한다.

## 아이콘 메트릭

SymbolsOnly 배포판의 PUA 및 IEC 전원 기호 매핑이 전체 아이콘 집합의 기준이다. 추가 아이콘의 진행 폭은 반각 1셀이다. 일반 아이콘은 종횡비를 유지하면서 셀 폭과 글줄 높이에 맞추고 가운데 배치한다. 문서 아이콘 `U+F0219`와 모래시계 `U+F252`에는 인접 문자와의 간격을 위해 양쪽에 셀 폭의 5%씩 여백을 둔다. 시계 `U+F43A`는 양쪽에 7%씩 여백을 두고, 작은 크기에서 테두리와 바늘이 뚜렷하게 보이도록 각각의 윤곽을 보정한다.

Powerline 구분자와 진행률 막대 조각은 공급 글꼴의 좌우 배치와 인접 셀 연결을 유지하도록 별도 변환한다. 공급 글꼴에서 글줄 위나 아래로 넘는 윤곽은 픽셀 반올림을 고려해 해당 경계에서 약 1/128 em 안쪽에 맞춘다. 가로 돌출 허용치는 반각 셀 폭의 1/16을 내림한 값이다. `U+EC03`은 공급 글꼴에서 이름이 `cod-blank`이고 윤곽이 비어 있음을 확인한 뒤 빈 아이콘으로 유지한다.

작은 크기에서 흐릿했던 아이콘 20개는 아이콘별로 획을 보강하거나 워드마크 높이를 조정한다. 획 보정에는 FreeType을 사용한다. 보정 후에도 진행 폭은 한 셀이며, 좌우에 셀 폭의 최소 2%씩 여백을 확보한다. Powerline 상태 아이콘 `U+E0A0`과 `U+E0A2`는 양쪽에 최소 5%의 여백을 확보한다. 대각선 구분자 `U+E0B9`, `U+E0BB`, `U+E0BD`, `U+E0BF`는 기존 가로 돌출과 셀 경계의 접합점을 유지하고 글줄을 벗어났던 꼭짓점만 조정한다.

Oracle(`U+E859`)과 DHL(`U+EF40`)은 워드마크의 윤곽 구성과 가로 배치를 유지하면서 높이를 각각 0.210 em과 0.175 em으로 조정한다. 두 아이콘의 높이 차이는 작은 크기에서 윤곽을 구분하는 데 도움이 된다. 한 셀 안의 로고 글자 자체는 작은 터미널 크기에서 읽기 어렵다.

## 아직 결정하지 않은 것

- 최종 지원 굵기와 시각적 자간
- 공개 릴리스의 애플리케이션 지원 범위와 전체 아이콘 재배포 조건

## 로컬 검수 ZIP

네 가지 스타일을 빌드한 뒤 `python scripts/package_preview.py`를 실행한다. 기본 출력은 `dist/munsamono-0.0.1-preview.zip`이다. 패키징은 네 TTF를 각각 다시 검증하고 설치 안내, 라이선스 자료, 예문과 SHA-256 목록을 묶는다. 같은 입력과 압축 환경에서 동일한 바이트의 ZIP을 생성한다. [공개 배포 전 확인할 사항](../LICENSES/README.md#공개-배포-전-확인할-사항)

## 검증 한계

IVS 검사는 기본·비기본 매핑 구분과 대상 자형까지 비교한다. TrueType 세로 원점은 `glyf`의 상단 경계와 `vmtx`의 상단 여백으로 결정된다. HarfBuzz 검사는 대표 문자열을 다루며 실제 애플리케이션의 조판, 힌팅과 Powerline 접합부는 렌더링으로 확인해야 한다. [OpenType vmtx 사양](https://learn.microsoft.com/en-us/typography/opentype/spec/vmtx#vertical-origin-and-advance-height)

한글·한자·가나·IVS의 원본 지원 범위를 유지한다. 향후 고정 입력을 갱신해 글리프 수가 한도를 초과하면 빌드를 실패 처리한다.

### 알려진 애플리케이션 호환성 제한

이전 개발 빌드인 `Font Project Mono`에서 기록한 제한 중 Windows Terminal의 예약 범위와 VS Code 편집기의 탭 정렬은 Munsa Mono에서도 재현했다. [검수 범위](PREVIEW.md#앱-검수-범위)

Windows Terminal 1.25.3131.0은 `U+EF20`~`U+EF7F`를 다운로드 가능 문자 집합(DRCS)에 사용한다. 글꼴에는 이 범위의 Nerd Fonts 아이콘 96개가 모두 매핑되어 있다. DHL(`U+EF40`)을 포함한 표본 36개는 내장 글리프 설정을 꺼도 빈칸으로 표시됐고, 범위 밖의 대조 아이콘 12개는 표시됐다. Hack Nerd Font Mono 3.4.0, Sarasa Fixed J Nerd Font 1.0.43-0, Harena Term J 1.0.3에서도 이 범위의 96개가 모두 빈칸으로 표시됐다. [Windows Terminal 1.25 렌더러](https://github.com/microsoft/terminal/blob/v1.25.3131.0/src/renderer/atlas/AtlasEngine.cpp#L844-L870) · [예약 문자 범위](https://github.com/microsoft/terminal/blob/v1.25.3131.0/src/renderer/atlas/BuiltinGlyphs.h#L25-L29)

Microsoft 이슈 #20503에는 Windows Terminal 1.24.11911.0에서 JetBrainsMono Nerd Font와 Segoe Fluent Icons로 재현한 결과가 있다. 신고자가 범위 밖의 아이콘으로 우회한 뒤 이슈를 닫았고, 수정 PR #20501은 병합 없이 닫혔다. Preview 1.26.3133.0에서도 같은 처리 경로가 소스에 남아 있다. [Microsoft 이슈 #20503](https://github.com/microsoft/terminal/issues/20503) · [수정 PR #20501](https://github.com/microsoft/terminal/pull/20501) · [Preview 1.26 렌더러](https://github.com/microsoft/terminal/blob/v1.26.3133.0/src/renderer/atlas/AtlasEngine.cpp#L844-L870)

Windows Terminal 1.25.3131.0에서 Microsoft 한글·일본어 입력기로 `A B`의 공백 앞에 `가`와 `か`를 각각 조합하면, 화면에서 조합 문자와 `B` 사이의 공백이 일시적으로 줄어든다. 조합을 확정하면 `A가 B`와 `Aか B`로 표시된다. Font Project Mono Regular와 Sarasa Fixed J Regular에서 동일하게 관찰됐다. Windows Terminal은 조합 중 오른쪽 글자가 가려지지 않도록 화면에 남아 있는 공백을 우선 사용한다. [Windows Terminal 조합 렌더링](https://github.com/microsoft/terminal/blob/v1.25.3131.0/src/renderer/base/renderer.cpp#L1171-L1263) · [관련 변경 #20041](https://github.com/microsoft/terminal/pull/20041)

위 한글 예문에서 조합 중 오른쪽 방향키를 누른 직후, 커서가 조합 문자 앞으로 잠시 이동했다가 공백 뒤에 자리 잡는 장면을 두 글꼴에서 포착했다. 콘솔에는 확정된 `가`가 방향키보다 먼저 전달됐으며, 확정된 문자열과 최종 커서 위치가 두 글꼴에서 일치했다. [입력기 재현 절차](../tests/specimen.txt) · [Windows Terminal의 조합 확정 및 키 전달 순서](https://github.com/microsoft/terminal/pull/20471)

Windows용 VS Code 1.147.0 편집기에서는 한 셀 폭의 보충 평면 문자 뒤에 탭이 놓이면 열 정렬이 어긋날 수 있다. 편집기는 탭 위치를 계산할 때 해당 문자의 UTF-16 코드 단위 두 개를 각각 한 열로 센다. 같은 위치에 탭을 둔 `A󰍲日`과 `AM日`을 비교하면, 탭 뒤 구분선이 아이콘(`U+F0372`)이 있는 줄에서 한 셀 왼쪽에 표시된다. VS Code 통합 터미널에서는 이 현상이 재현되지 않았다. 편집기에서 열을 맞춰야 할 경우 해당 탭을 필요한 수의 공백으로 바꿀 수 있다. [VS Code 1.147.0 편집기 렌더러](https://raw.githubusercontent.com/microsoft/vscode/1.147.0/src/vs/editor/common/viewLayout/viewLineRenderer.ts#L1066-L1159)

Windows 메모장 11.2609.11.0에서 평문 예문의 NFD 한글 자모는 음절로 합쳐지지 않았고, NFD 가나의 결합 탁점은 NFC와 다른 위치에 표시됐다. 같은 현상이 설치된 Sarasa Fixed J Nerd Font에서도 재현됐다. 동일한 Font Project Mono TTF와 예문을 사용한 Chrome과 VS Code 편집기에서는 NFC와 NFD의 구분선이 같은 위치에 표시됐다.
