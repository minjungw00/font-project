# 라이선스와 공개 배포 검토

기반 글꼴 Sarasa Gothic v1.0.43의 원문 라이선스는 [Sarasa-OFL.txt](Sarasa-OFL.txt)에 보존합니다. 파생 글꼴에는 OFL 1.1 및 모든 관련 저작권 고지를 유지해야 합니다. Sarasa가 계승한 예약 이름 Source를 새 패밀리 이름에 사용하지 않습니다.

검수 묶음은 SymbolsOnly 배포판의 MIT 고지와 확인한 아이콘별 원문을 함께 제공합니다. 아이콘 세트별 출처, 버전, 원문과 바이너리 대조 결과는 [출처 자료 목록](upstream/README.md)에 있습니다. 패키지를 만들 때 SymbolsOnly의 라이선스가 `LICENSES/NerdFonts-SymbolsOnly-MIT.txt`로 복사됩니다. [Sarasa v1.0.43 LICENSE](https://github.com/be5invis/Sarasa-Gothic/blob/v1.0.43/LICENSE) · [Nerd Fonts v3.5.1 라이선스 감사](https://github.com/ryanoasis/nerd-fonts/blob/v3.5.1/license-audit.md)

## 변경 및 저작자 고지

Munsa Mono는 Sarasa Fixed J와 Symbols Nerd Font Mono에서 파생되었습니다. Sarasa의 중복·미참조 글리프를 정리하고 패밀리 이름과 TrueType 플래그를 수정했습니다. Symbols Nerd Font Mono의 아이콘을 한 셀에 맞춰 확대·축소하거나 재배치했고 일부 윤곽을 보정했습니다. Powerline 기호 중 일부는 기반 글꼴의 윤곽을 보정했습니다. Sarasa와 SymbolsOnly의 저작권자, 아이콘 세트별 저작자 및 기여자는 동봉 고지와 출처 자료 목록에 기재되어 있습니다.

## 공개 배포 전 확인할 사항

필수 MDI 로고 9개와 관련 매핑의 사용 조건을 [브랜드 아이콘 권리 검토](upstream/Brand-Rights.md)에 기록했습니다. Font Logos의 `U+F31F` Artix는 공식 원본과 공급 SVG 양쪽에서 CC BY-NC-SA 4.0이 확인됐으며, 네 TTF의 실제 윤곽도 이 도안과 대조했습니다. 이 도안을 단일 OFL TTF에 유지하려면 비상업 제한과 별도로 상업적 사용을 포괄하는 허가가 필요합니다. [Artix 공식 도안 기록](https://gitea.artixlinux.org/api/v1/repos/artix/artwork/contents/logo/Signet_BW.svg?ref=master) · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.en)

- **Material Design Icons 6.8.96.** 당시 배포본의 고지는 아이콘에 개별 조건이 적용될 수 있다고 설명합니다. 현재 Pictogrammers 문서는 브랜드·로고 분류를 라이선스 적용 대상에서 제외합니다. Apple, Microsoft, Ubuntu를 포함한 **190개**의 수정·재배포 근거를 더 확인해야 합니다. [코드 포인트 목록](upstream/MaterialDesign-Brand-Logo.csv) · [6.8.96 원본 고지 대조](upstream/README.md#material-design-icons) · [Pictogrammers 라이선스](https://pictogrammers.com/docs/general/license/)
- **Font Awesome Extension 0.0.3.** 원저자가 MIT 고지를 추가한 커밋의 TTF와 Nerd Fonts 공급 TTF가 일치합니다. 이 고지를 동봉합니다. Nintendo, PlayStation, Xbox 등 제3자 로고의 수정·재배포 근거는 개별 확인이 필요합니다. [원저자의 MIT 고지](upstream/FontAwesomeExtension-MIT.txt) · [바이너리 대조](upstream/README.md#font-awesome-extension)
- **기타 브랜드 아이콘.** Font Logos 1.4.0의 Unlicense 원문을 확인했습니다. 상표와 제3자 도안 권한은 Font Logos, Font Awesome Brands, Devicons 등에도 아이콘별로 확인이 필요합니다. [Font Logos 원문](upstream/FontLogos-1.4.0.txt) · [Font Logos의 상표 고지](https://github.com/lukas-w/font-logos/blob/v1.4.0/README.md) · [Font Awesome Free 라이선스](https://fontawesome.com/license/free)

실제 포함된 아이콘의 재배포 조건을 확인하고 고지를 완성한 뒤 글꼴 바이너리를 공개 릴리스합니다.
