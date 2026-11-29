# Munsa (문사·文紗)

[English](README.md) · **한국어** · [日本語](README.ja.md)

**Munsa Mono**는 한국어·일본어·영어가 섞인 코드와 터미널 텍스트를 위한 오픈소스 고정폭 글꼴입니다. Iosevka와 Source Han Sans를 조합한 Sarasa Fixed J를 바탕으로, 다국어 문자와 Nerd Fonts 아이콘을 한 패밀리에서 제공합니다. 문사(文紗)라는 이름에는 여러 언어의 문자와 아이콘을 하나의 서체로 엮는다는 뜻을 담았습니다.

## 글꼴 사양

- 영문과 전각 문자의 진행 폭은 각각 한 셀과 두 셀입니다. em dash는 한 셀이며, 코딩 연산자는 개별 문자로 표시됩니다.
- 한글·가나·한자와 이체자 시퀀스(IVS)를 지원하며, 기본 한자에는 일본식 자형을 사용합니다.
- Material Design Icons를 포함한 Nerd Fonts 아이콘을 제공합니다. 추가 아이콘의 진행 폭은 한 셀이며, 일반 아이콘의 윤곽은 셀 안에 맞춥니다. Powerline과 진행률 막대는 인접 셀과의 연결을 고려해 배치합니다.
- Regular, Bold, Italic, Bold Italic 네 스타일로 구성됩니다.

## 설치

GitHub Releases에서 ZIP을 내려받아 `fonts/`의 TTF 네 개를 설치하고, 앱의 글꼴 설정에서 **Munsa Mono**를 선택합니다. [최신 릴리스](https://github.com/minjungw00/font-project/releases/latest) · [설치 및 호환성 안내](docs/PREVIEW.md)

## 소스에서 빌드 (Ubuntu / WSL)

```bash
sudo apt update
sudo apt install -y python3 python3-venv p7zip-full libharfbuzz-bin libfreetype6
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

빌드는 고정된 Sarasa Fixed J와 Symbols Nerd Font Mono를 사용합니다. fontTools로 원본의 중복 글리프와 미참조 글리프를 정리하고, 추가 아이콘의 윤곽을 셀에 맞춰 통합합니다. 문자 자형·메트릭·IVS·OpenType 조판 정보와 아이콘을 검증한 뒤 `dist/`에 개발용 TTF를 생성합니다. 개별 출력은 `python scripts/project.py verify --style Regular dist/munsamono-Regular.ttf`로 다시 검사할 수 있습니다.

- [설계와 빌드](docs/DESIGN.md)
- [고정된 upstream 입력](config/sources.json)
- [지원 문자 목록](tests/supported-characters.txt)
- [렌더링 시험 텍스트](tests/specimen.txt)

## 라이선스

프로젝트에서 작성한 빌드·검증·패키징 코드는 MIT 라이선스로 제공되며, 저작권자는 `minjungw00`입니다. 글꼴과 아이콘의 저작권 및 라이선스 고지는 별도로 제공됩니다. [빌드 코드 라이선스](LICENSE) · [글꼴과 아이콘 고지](LICENSES/README.md)
