# font-project

한국어·일본어·영어를 위한 독립 고정폭 Nerd Font 개발 프로젝트입니다. 최종 글꼴 이름은 아직 결정하지 않았습니다.

## 설계 목표

- Sarasa Fixed J (Iosevka + Source Han Sans) 기반, CJK 자형의 비례와 일본식 기본 한자 자형 보존
- 영문 반각 / CJK 전각 1:2, 코딩 리가처 제외, 반각 em dash
- Material Design Icons를 포함한 Nerd Fonts 아이콘 전체 지원 목표
- 추가 아이콘의 advance width는 반각 1칸, 실제 윤곽도 셀을 넘지 않도록 검증
- Windows Terminal, VS Code, Chrome, 메모장 등에서 단일 TTF 패밀리로 사용
- 기존 한글·가나·한자 및 IVS(이체자 시퀀스)를 자동으로 삭제하지 않음

## 상태

네 스타일의 개발용 TTF를 로컬에서 빌드할 수 있습니다. 기존 문자와 이체자 시퀀스(IVS)를 유지하면서 고정 버전의 Nerd Fonts 아이콘을 OpenType의 65,535개 글리프 한도 안에 통합합니다. Windows 앱별 렌더링 검증과 공개 릴리스 준비가 남아 있습니다.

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

`Font Project Mono`는 개발용 임시 패밀리 이름입니다. 최종 이름과 라이선스 고지는 릴리스 전에 확정합니다.

- [설계 및 작업 순서](docs/DESIGN.md)
- [고정된 upstream 입력](config/sources.json)
- [라이선스 관리](LICENSES/README.md)
- [렌더링 시험 텍스트](tests/specimen.txt)
