# Munsa Mono 검수용 패키지

Munsa (문사·文紗)의 고정폭 글꼴입니다. 한국어·일본어·영어를 함께 쓰는 코드와 터미널을 위한 글꼴로, 영문과 Nerd Fonts 아이콘은 한 셀, 전각 문자는 두 셀을 사용합니다.

## 설치

ZIP을 풀고 `fonts/`의 TTF 네 개를 설치합니다.

- **Windows**에서 각 TTF를 열고 **설치**를 선택합니다.
- **Linux**에서 TTF 네 개를 사용자 글꼴 디렉터리(기본값 `~/.local/share/fonts/`)에 복사합니다. 앱에 새 글꼴이 보이지 않으면 `fc-cache -f`를 실행하고 앱을 다시 엽니다.

앱의 글꼴 설정에서 **Munsa Mono**를 선택합니다. 이전 개발 빌드를 설치한 환경에서는 `Font Project Mono`가 별도 패밀리로 표시됩니다.

## 앱 검수 범위

Munsa Mono 검수 빌드의 네 TTF는 Windows WPF와 Linux Fontconfig의 별도 글꼴 모음에서 굵기와 스타일에 맞게 선택됐습니다. WPF에서는 영문, 한글, 한자, 가나와 Nerd Fonts 아이콘의 대표 문자 7개에서 진행 폭을 확인했습니다.

- **Windows Terminal 1.25.3131.0, 12pt.** 한·일·영과 아이콘이 섞인 예문에서 열 정렬, 커서 위치, 전각 문자의 80열 자동 줄바꿈을 확인했습니다. Powerline과 진행률 막대가 표시됐습니다. 앱의 예약 범위에 속한 아이콘 세 개(`U+EF20`, `U+EF40`, `U+EF7F`)는 각각 한 셀을 차지한 채 빈칸으로 표시됐으며, 범위 바로 앞뒤의 대조 아이콘은 표시됐습니다.
- **VS Code 1.148.0, 16px.** 편집기의 혼용 예문과 NFC·NFD 한글 및 가나의 열 정렬을 확인했습니다. 편집기와 같은 글꼴 설정에서 굵기·이탤릭을 조합했을 때 실제 Munsa Mono 네 스타일이 선택됐습니다. 통합 터미널에서는 혼용 예문의 커서 위치와 전각 문자의 자동 줄바꿈을 확인했습니다. 편집기에서 한 셀 폭의 보충 평면 아이콘(`U+F0372`) 뒤에 탭을 두면 구분선이 한 셀 앞에 표시됐고, 탭을 공백으로 바꾸면 열이 맞았습니다.

아래 결과는 Munsa Mono의 이전 개발 빌드인 `Font Project Mono`로 확인했습니다.

- Windows DirectWrite와 Linux Fontconfig의 별도 글꼴 모음에서 패밀리를 선택하고 굵기와 이탤릭을 지정했을 때 각 스타일에 해당하는 TTF가 선택됐습니다.
- 네 스타일을 Windows Terminal 1.25.3131.0과 VS Code 1.147.0에서 검사했습니다. 터미널에서는 한·일·영과 아이콘이 섞인 예문의 커서 위치, 줄바꿈, Powerline과 진행률 막대를 확인했습니다. Windows Terminal은 9·12pt, VS Code 통합 터미널은 12·16px에서 검사했습니다. VS Code 편집기가 네 스타일을 각각 선택하는 것도 확인했습니다.
- Windows Terminal 1.25.3131.0에서 `U+EF20`~`U+EF7F`에 있는 아이콘은 앱의 다운로드 가능 문자 집합과 충돌합니다. DHL(`U+EF40`)을 포함한 표본은 한 셀을 차지하며 빈칸으로 표시됐습니다. 내장 글리프 설정을 꺼도 동일하게 재현됩니다. 경계 문자와 혼용 예문은 `specimen.txt`에 있습니다. [Microsoft 이슈 #20503](https://github.com/microsoft/terminal/issues/20503) · [수정 PR #20501 (병합 없이 종료)](https://github.com/microsoft/terminal/pull/20501)
- Windows Terminal 1.25.3131.0에서 Microsoft 한글·일본어 입력기로 공백 앞에 문자를 조합하면 화면에서 그 공백이 일시적으로 좁아질 수 있습니다. 한글 조합 중 오른쪽 방향키를 누른 직후에는 커서가 잠시 조합 글자의 시작 위치로 돌아가는 경우도 관찰했습니다. 두 현상은 Font Project Mono와 Sarasa Fixed J의 Regular에서 재현됐으며, 확정된 문자열에는 기존 공백이 있었습니다. 재현 절차는 `specimen.txt`에 있습니다. [Windows Terminal 조합 표시 방식](https://github.com/microsoft/terminal/pull/20041)
- VS Code 1.147.0 편집기에서 `U+F0372` 같은 한 셀 폭의 보충 평면 문자 뒤 탭은 기준보다 한 셀 앞에 표시될 수 있습니다. 열 정렬이 필요한 곳에서는 공백으로 맞출 수 있습니다.
- VS Code 통합 터미널에서는 자체 기호 렌더링(`terminal.integrated.customGlyphs`)을 끄면 진행률 막대의 셀 접합부가 흐리게 보일 수 있습니다. 16px에서 이 설정을 켰을 때 접합부의 흐린 선이 사라졌습니다.
- Windows Chrome 158에서 전체 TTF 네 스타일을 웹 글꼴로 불러오고 한·일·영과 아이콘을 표시했습니다.
- Windows 메모장 11.2609.11.0에서 NFD 한글 자모 합성과 가나 결합 탁점 표시의 차이가 관찰됐습니다.

## 패키지 정보

`manifest.json`에는 버전, 스타일별 글리프 수, 문자 및 IVS 수가 있습니다. `SHA256SUMS.txt`는 묶음 안의 글꼴과 문서를 대조하는 데 사용합니다. `sources.json`은 기반 글꼴과 아이콘 공급원의 버전과 체크섬을 기록합니다. `specimen.txt`에는 열 정렬과 아이콘 등을 확인할 수 있는 예문이 있습니다. `supported-characters.txt`에는 네 스타일이 공통으로 지원하는 코드 포인트 61,806개와 이체자 시퀀스 14,796개가 들어 있습니다.

이 ZIP은 로컬 검수용입니다. `LICENSES/`에는 기반 글꼴의 OFL 1.1과 아이콘별 저작권·라이선스 고지가 있습니다. `LICENSES/upstream/README.md`에 사용 버전과 대조 근거를, `LICENSES/README.md`에 변경 내역과 공개 배포 전에 확인할 권리 범위를 기록했습니다.
