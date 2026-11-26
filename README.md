# font-project

`Font Project Mono`는 한국어·일본어·영어가 섞인 코드와 터미널 텍스트를 위한 오픈소스 고정폭 글꼴입니다. Iosevka와 Source Han Sans를 조합한 Sarasa Fixed J를 바탕으로, 다국어 문자와 Nerd Fonts 아이콘을 한 패밀리에서 제공합니다.

## 글꼴 사양

- 영문과 전각 문자의 진행 폭은 각각 한 셀과 두 셀입니다. em dash는 한 셀이며, 코딩 연산자는 개별 문자로 표시됩니다.
- 한글·가나·한자와 이체자 시퀀스(IVS)를 지원하며, 기본 한자에는 일본식 자형을 사용합니다.
- Material Design Icons를 포함한 Nerd Fonts 아이콘을 제공합니다. 추가 아이콘의 진행 폭은 한 셀이며, 일반 아이콘의 윤곽은 셀 안에 맞춥니다. Powerline과 진행률 막대는 인접 셀과의 연결을 고려해 배치합니다.
- Regular, Bold, Italic, Bold Italic 네 스타일로 구성됩니다.

## 개발 상태

`Font Project Mono`는 임시 패밀리 이름입니다. 개발용 TTF로 Windows Terminal, VS Code, Chrome, Windows 메모장에서 대표 예문의 렌더링을 확인했습니다. 공개 릴리스 준비가 남아 있습니다. [알려진 애플리케이션 호환성 제한](docs/DESIGN.md#알려진-애플리케이션-호환성-제한)

## 시작하기 (Ubuntu / WSL)

```bash
sudo apt update
sudo apt install -y python3 python3-venv p7zip-full libharfbuzz-bin
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/project.py fetch
python scripts/project.py inspect
python -m unittest discover -s tests -v
for style in Regular Bold Italic 'Bold Italic'; do
    python scripts/project.py build --style "$style" || break
done
```

빌드는 고정된 Sarasa Fixed J와 Symbols Nerd Font Mono를 사용합니다. fontTools로 원본의 중복 글리프와 미참조 글리프를 정리하고, 추가 아이콘의 윤곽을 셀에 맞춰 통합합니다. 원본 자형·메트릭·IVS·OpenType 조판 정보와 아이콘을 검증한 뒤 `dist/`에 개발용 TTF를 생성합니다. 개별 출력은 `python scripts/project.py verify --style Regular dist/fontprojectmono-Regular.ttf`로 다시 검사할 수 있습니다.

- [설계 및 작업 순서](docs/DESIGN.md)
- [고정된 upstream 입력](config/sources.json)
- [라이선스 관리](LICENSES/README.md)
- [렌더링 시험 텍스트](tests/specimen.txt)
