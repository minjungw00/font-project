# 브랜드 아이콘 권리 검토

Munsa Mono 0.0.1에 포함된 도안 가운데 `config/project.json`의 필수 아이콘과 MDI 6.8.96 브랜드·로고 분류가 겹치는 코드 포인트 9개, Nerd Fonts v3.5.1에서 같은 브랜드나 제품군을 나타내는 관련 코드 포인트 26개를 검토했습니다. 필수 글리프는 Nerd Fonts 공급 TTF와 MDI 원본 SVG의 코드 포인트를 대조하고 Regular의 윤곽을 비교했습니다. 관련 매핑에는 다른 아이콘 세트의 도안도 있습니다. [MDI 분류 기록](MaterialDesign-Brand-Logo.csv) · [Nerd Fonts v3.5.1 매핑](https://github.com/ryanoasis/nerd-fonts/blob/v3.5.1/glyphnames.json)

검토 범위는 제3자 도안을 수정해 단일 OFL 1.1 TTF에 넣고, 다운스트림의 사용·수정·재배포 권한을 유지한 채 공개하는 경우입니다. 도안의 저작권 허가와 상표 표시 조건을 함께 확인해야 합니다. [OFL 1.1 제1–5항](https://openfontlicense.org/open-font-license-official-text/)

## 필수 로고

| 브랜드와 필수 MDI 매핑 | 관련 매핑 | 확인 결과 |
| --- | --- | --- |
| Apple `U+F0035` | `U+E711` `U+F179` `U+F302` | Apple의 공개 지침은 로고와 시각 기호 사용에 서면 상표 허가를 요구합니다. 이 도안을 글꼴에 넣고 재배포하는 데 적용할 공개 허가는 확인하지 못했습니다. [Apple 저작권·상표 지침](https://www.apple.com/legal/intellectual-property/guidelinesfor3rdparties.html) |
| Microsoft `U+F0372` | Microsoft `U+ED04`, Windows `U+E70F` `U+F17A` `U+F05B3` `U+F0A21` | 네 사각형으로 구성된 Microsoft 표식입니다. Microsoft의 공개 지침은 로고와 아이콘에 서면 또는 명시적 허가를 요구합니다. 관련 Windows 도안에도 각각 적용되는 허가 범위를 확인해야 합니다. [Microsoft 브랜드 지침](https://www.microsoft.com/en-us/legal/intellectualproperty/trademarks) |
| Ubuntu `U+F0548` | `U+E73A` `U+EF72` `U+F31B` | Circle of Friends를 넣은 원형 도안입니다. Canonical 정책에는 서면 허가와 비상업적 커뮤니티 활동의 조건이 있습니다. 자유로운 수정·상업 재사용이 가능한 TTF에 넣을 권한은 확인하지 못했습니다. [Canonical 정책 제4·6·7절](https://canonical.com/legal/intellectual-property-policy) |
| Linux Mint `U+F08ED` | `U+E924` `U+F30E` | MDI 도안은 Linux Mint의 공개 `leaf-mono.svg`와 유사하며 바깥 윤곽이 다릅니다. 공식 FAQ는 제휴·공식성을 오인시키지 않는 범위에서 디자인과 문서 등에 로고를 사용할 수 있다고 설명합니다. 변형된 윤곽의 글꼴 내 재배포·재허가 범위는 확인이 필요합니다. [Linux Mint 공식 도안](https://github.com/linuxmint/brand-logo/blob/540ac3b08e987866d77a340f557f994c988ac2ae/leaf-mono.svg) · [Linux Mint FAQ](https://www.linuxmint.com/faq.php) |
| Linux / Tux `U+F033D` | `U+E712` `U+F17C` `U+F31A` | Larry Ewing의 원본은 Ewing과 GIMP를 요청 시 표기하는 조건으로 사용·수정이 허용됩니다. MDI 도안은 원본보다 단순화됐으며 정확한 출처는 확인하지 못했습니다. Font Logos `U+F31A`도 시각적으로 원본 Tux에 가까운 별도 도안입니다. 추적 가능한 원본이나 공개된 벡터 재작업본을 사용할 근거가 있습니다. [Ewing 원문 보존본](https://web.archive.org/web/20190507094117/https://isc.tamu.edu/~lewing/linux/) · [커널 FAQ](https://kernel.org/faq.html) · [Garrett LeSage와 IFo Hancroft의 CC0 벡터](https://github.com/garrett/Tux) |
| Gentoo `U+F08E8` | `U+E7E6` `U+F30D` | 공식 도안 페이지는 벡터 도안에 CC BY-SA 2.5, 클래식 도안에 CC BY-SA 4.0을 명시합니다. MDI는 단색 단순화 도안으로 정확한 기원을 확인하지 못했습니다. `U+F30D`의 SVG에는 CC BY-SA 2.5와 원저자 정보가 명시돼 있습니다. 상표 지침, 동일조건변경허락 및 단일 OFL TTF 요건을 함께 충족할 근거가 필요합니다. [Gentoo 도안과 라이선스](https://www.gentoo.org/inside-gentoo/artwork/gentoo-logo.html) · [Gentoo 상표 지침](https://www.gentoo.org/inside-gentoo/foundation/name-logo-guidelines.html) · [Font Logos 원본 SVG](https://github.com/lukas-w/font-logos/blob/v1.4.0/vectors/gentoo.svg) |
| Fedora `U+F08DB` | `U+E7D9` `U+EF46` `U+F30A` `U+F30B` | Red Hat의 공개 지침은 허가가 필요 없는 사용에 Fedora 홍보, 브랜드 표준 준수, 상표 고지 등의 조건을 두며 로고 변형을 금지합니다. 이 단색 글리프를 범용 TTF에 배포하는 데 적용할 허가는 확인하지 못했습니다. [Fedora 공식 상표 지침](https://gitlab.com/fedora/legal/fedora-legal-docs/-/raw/main/modules/ROOT/pages/trademarks.adoc) |
| Arch Linux `U+F08C7` | `U+E732` `U+F303` | 공식 지침은 로고 표시 시 `™`를 유지해야 한다고 명시합니다. MDI와 Munsa Mono의 `U+F08C7`에는 `™`가 없으며, Font Logos `U+F303`에는 있습니다. 공식 정책의 비상업적 커뮤니티 사용 등 허용 범위를 글꼴 재배포에 적용할 수 있는지도 확인이 필요합니다. [Arch Linux 상표 정책](https://terms.archlinux.org/docs/trademark-policy/) |
| Debian `U+F08DA` | `U+E77D` `U+F306` | 시각 대조에서 공개 소용돌이 도안과 유사합니다. 공개 도안의 LGPL 3 이상 또는 CC BY-SA 3.0 선택권과 저작권자 SPI를 확인했습니다. 개별 글리프의 제작 경로와 선택한 조건을 단일 OFL TTF에서 충족할 수 있는지 확인이 필요합니다. [공개 도안과 라이선스](https://www.debian.org/logos/) · [Debian 상표 정책](https://www.debian.org/trademark) |

## Font Logos 1.4.0 도안별 라이선스

Font Logos 1.4.0 공식 ZIP의 TTF는 Nerd Fonts v3.5.1 공급 TTF와 바이트 단위로 일치합니다. ZIP의 `vectors/`에 있는 SVG 134개 가운데 `cc:license` 항목을 담은 파일 6개를 아래에 기록했습니다. 해당 코드 포인트는 Munsa Mono의 네 스타일에 모두 있습니다. [Font Logos 공식 ZIP](https://github.com/lukas-w/font-logos/releases/download/v1.4.0/font-logos-1.4.0.zip)

| 코드 포인트와 도안 | SVG에 기록된 라이선스 | 확인 결과 |
| --- | --- | --- |
| `U+F31F` [Artix](https://github.com/lukas-w/font-logos/blob/v1.4.0/vectors/artix.svg) | CC BY-NC-SA 4.0 | Artix 공식 `Signet_BW.svg`에도 같은 라이선스가 명시되어 있습니다. 비상업 조건을 유지한 채 이 도안에 OFL의 상업적 사용 권한까지 부여할 수 없으므로, 현재 도안을 유지하려면 별도 허가가 필요합니다. [Artix 공식 SVG와 파일 식별자](https://gitea.artixlinux.org/api/v1/repos/artix/artwork/contents/logo/Signet_BW.svg?ref=master) · [CC BY-NC-SA 4.0 제2·3절](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.en) |
| `U+F30D` [Gentoo](https://github.com/lukas-w/font-logos/blob/v1.4.0/vectors/gentoo.svg) | CC BY-SA 2.5 | Sebastian Pipping의 단색 재작업본이며 Lennart Andre Rolland와 Gentoo Foundation의 권리 정보가 남아 있습니다. 공식 도안 페이지의 벡터 라이선스와 일치합니다. [Gentoo 원본 고지](https://www.gentoo.org/inside-gentoo/artwork/gentoo-logo.html) · [CC BY-SA 2.5 제4절](https://creativecommons.org/licenses/by-sa/2.5/legalcode) |
| `U+F330` [Codeberg](https://github.com/lukas-w/font-logos/blob/v1.4.0/vectors/codeberg.svg) | CC0 1.0 | SVG는 Robert Martinez를 저작자로 기재하고 Codeberg e.V.의 상표임을 기록합니다. [도안 제작자 기록](https://libonda.org/codeberg/) · [Codeberg 도안·상표 고지](https://forgejo.org/docs/latest/license/) |
| `U+F301` [AOSC](https://github.com/lukas-w/font-logos/blob/v1.4.0/vectors/aosc.svg) | CC0 1.0 | SVG는 Anthon OS4 로고와 Junde Yi를 명시합니다. 해당 버전의 원본 도안과 상표 조건은 추가 대조 대상입니다. [AOSC 도안 저장소](https://github.com/AOSC-Dev/LOGO) |
| `U+F309` [elementary OS](https://github.com/lukas-w/font-logos/blob/v1.4.0/vectors/elementary.svg) | CC BY-SA 2.5 | SVG의 제목과 저작자 정보는 Gentoo 도안을 가리킵니다. elementary OS 도안의 권리 근거는 별도로 확인해야 합니다. |
| `U+F32E` [Void Linux](https://github.com/lukas-w/font-logos/blob/v1.4.0/vectors/void.svg) | CC0 1.0 | 공급 SVG의 제목과 저작자 정보는 Anthon OS4 도안을 가리킵니다. 두 외곽 경로를 Void Linux의 공식 SVG와 대조했습니다. 공식 패키지는 아트워크를 퍼블릭 도메인으로 표기합니다. [공식 SVG](https://github.com/void-linux/void-packages/blob/f578bc2984db3c9afddc992100388e4e6f9840d0/srcpkgs/void-artwork/files/icons/void-logo-notext.svg) · [공식 패키지 고지](https://github.com/void-linux/void-packages/blob/f578bc2984db3c9afddc992100388e4e6f9840d0/srcpkgs/void-artwork/template) |

Artix 원본의 Git blob은 `ce2129e2a872f959e77a157ea016876bf9863d11`입니다. 공식 SVG와 Font Logos SVG의 외곽 상자를 기준으로 세 삼각형의 꼭짓점 아홉 개를 정규화했습니다. 두 SVG의 최대 좌표 차이는 `0.000000035` 미만이고, 현재 네 TTF의 글리프와 Font Logos SVG 사이의 최대 차이는 `0.00201` 미만입니다. 이 대조를 통해 라이선스가 표시된 단색 도안과 실제 배포 대상 글리프의 연결을 확인했습니다.
