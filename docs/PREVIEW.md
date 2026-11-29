# Munsa Mono 설치와 호환성

Munsa (문사·文紗)의 고정폭 글꼴입니다. 한국어·일본어·영어를 함께 쓰는 코드와 터미널을 위한 글꼴로, 영문과 Nerd Fonts 아이콘은 한 셀, 전각 문자는 두 셀을 사용합니다.

## 설치

ZIP을 풀고 `fonts/`의 TTF 네 개를 설치합니다.

- **Windows**에서 각 TTF를 열고 **설치**를 선택합니다.
- **Linux**에서 TTF 네 개를 사용자 글꼴 디렉터리(기본값 `~/.local/share/fonts/`)에 복사합니다. 앱에 새 글꼴이 보이지 않으면 `fc-cache -f`를 실행하고 앱을 다시 엽니다.

앱의 글꼴 설정에서 **Munsa Mono**를 선택합니다.

## 앱 검수 범위

Windows WPF와 Linux Fontconfig의 별도 글꼴 모음에서 Munsa Mono 0.0.1의 네 TTF가 굵기와 스타일에 맞게 선택됐습니다. WPF에서 영문·한글·한자·가나와 Nerd Fonts 아이콘의 대표 문자 폭도 확인했습니다.

- **Windows Terminal 1.25.3131.0, 12pt.** 한·일·영과 아이콘 혼용 예문의 열 정렬, 커서 위치, 전각 문자의 80열 자동 줄바꿈을 확인했습니다. Powerline과 진행률 막대가 표시됐습니다.
- **VS Code 1.148.0, 16px.** 편집기에서 네 스타일의 선택, 혼용 예문과 NFC·NFD 한글 및 가나의 열 정렬을 확인했습니다. 통합 터미널에서는 커서 위치와 전각 문자의 자동 줄바꿈을 확인했습니다.

### 알려진 애플리케이션 호환성 제한

- **Windows Terminal 1.25.3131.0의 예약 문자.** 앱이 `U+EF20`~`U+EF7F`를 다운로드 가능 문자 집합(DRCS)에 사용합니다. 이 범위의 아이콘 표본(`U+EF20`, `U+EF40`, `U+EF7F`)은 한 셀을 차지하며 빈칸으로 표시됐습니다. 시험 예문은 `specimen.txt`에 있습니다. [Microsoft 이슈 #20503](https://github.com/microsoft/terminal/issues/20503) · [렌더러의 예약 범위](https://github.com/microsoft/terminal/blob/v1.25.3131.0/src/renderer/atlas/BuiltinGlyphs.h#L25-L29)
- **Windows Terminal 1.25.3131.0의 입력기 표시.** Microsoft 한글·일본어 입력기로 공백 앞에서 조합하면 화면의 공백이 일시적으로 줄어들 수 있습니다. 한글 조합 중 오른쪽 방향키를 누르면 커서가 잠시 조합 글자의 시작 위치로 돌아갈 수 있습니다. 두 현상은 이전 개발 빌드와 Sarasa Fixed J에서 관찰했습니다. 입력 확정 뒤에는 공백과 최종 커서 위치가 정상적으로 표시됐습니다. [조합 표시 방식](https://github.com/microsoft/terminal/pull/20041) · [조합 확정 및 키 전달 순서](https://github.com/microsoft/terminal/pull/20471)
- **VS Code 1.148.0 편집기의 탭 정렬.** `U+F0372`처럼 한 셀을 쓰는 보충 평면 문자 뒤에 탭을 두면 구분선이 한 셀 앞에 표시될 수 있습니다. 탭을 필요한 수의 공백으로 바꾸면 열이 맞습니다. [편집기 렌더러](https://github.com/microsoft/vscode/blob/1.148.0/src/vs/editor/common/viewLayout/viewLineRenderer.ts)
- **VS Code 1.147.0 통합 터미널의 진행률 막대.** 이전 개발 빌드의 16px 검수에서 자체 기호 렌더링(`terminal.integrated.customGlyphs`)을 켜면 셀 접합부의 흐린 선이 사라졌습니다.
- **Windows 메모장 11.2609.11.0의 분해형 문자.** 이전 개발 빌드와 Sarasa Fixed J Nerd Font에서 NFD 한글 자모와 가나 결합 탁점이 NFC와 다르게 표시됐습니다.

## 패키지 정보

`manifest.json`에는 버전, 스타일별 글리프 수, 문자 및 IVS 수가 있습니다. `SHA256SUMS.txt`는 묶음 안의 글꼴과 문서를 대조하는 데 사용합니다. `sources.json`은 기반 글꼴과 아이콘 공급원의 버전과 체크섬을 기록합니다. `specimen.txt`에는 열 정렬과 아이콘 등을 확인할 수 있는 예문이 있습니다. `supported-characters.txt`에는 네 스타일이 공통으로 지원하는 코드 포인트 61,806개와 이체자 시퀀스 14,796개가 들어 있습니다.

`LICENSES/OFL.txt`에는 Munsa Mono의 OFL 1.1 고지와 예약 글꼴 이름이 있습니다. `LICENSES/`에 기반 글꼴의 라이선스 원문과 아이콘별 고지도 동봉합니다. `LICENSES/upstream/README.md`에서 아이콘의 출처와 버전을, `LICENSES/README.md`에서 Munsa Mono의 변경 내역을 확인할 수 있습니다.
