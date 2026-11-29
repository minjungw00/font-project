# Munsa (문사·文紗)

[English](README.md) · [한국어](README.ko.md) · **日本語**

**Munsa Mono** は、コードやターミナルで韓国語・日本語・英語を併用するためのオープンソース等幅フォントです。Iosevka と Source Han Sans を組み合わせた Sarasa Fixed J をベースに、多言語の文字と Nerd Fonts のアイコンを一つのフォントファミリーに収めています。Munsa（文紗）という名前には、さまざまな言語の文字とアイコンを一つの書体に織り合わせるという意味を込めています。

## フォントの特徴

- 欧文文字と全角文字の送り幅は、それぞれ1セルと2セルです。em ダッシュは1セルで、コードの演算子は一文字ずつ表示します。
- ハングル、かな、漢字、および異体字シーケンス（IVS）に対応します。既定の漢字字形は日本語向けです。
- Material Design Icons を含む Nerd Fonts のアイコンを収録しています。追加したアイコンの送り幅は1セルです。一般的なアイコンの輪郭はセル内に収め、Powerline の区切り記号とプログレスバーは隣り合うセルでつながるように配置しています。
- Regular、Bold、Italic、Bold Italic の4スタイルを収録しています。

## インストール

GitHub Releases から ZIP をダウンロードし、`fonts/` にある4つの TTF ファイルをインストールします。アプリのフォント設定で **Munsa Mono** を選択してください。 [最新リリース](https://github.com/minjungw00/font-project/releases/latest) · [インストールと互換性の案内（韓国語）](docs/PREVIEW.md)

## ソースからのビルド（Ubuntu / WSL）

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

ビルドには、バージョンを固定した Sarasa Fixed J と Symbols Nerd Font Mono を使用します。fontTools で重複グリフを統合し、参照されていないグリフを整理したうえで、追加アイコンの輪郭をセルに合わせて組み込みます。文字の字形、メトリクス、IVS、OpenType の組版情報、アイコンを検証し、開発用の TTF を `dist/` に出力します。個別のファイルは `python scripts/project.py verify --style Regular dist/munsamono-Regular.ttf` で再検証できます。

- [設計とビルド（韓国語）](docs/DESIGN.md)
- [バージョンを固定した入力データ](config/sources.json)
- [対応文字一覧](tests/supported-characters.txt)
- [表示確認用サンプル](tests/specimen.txt)

## ライセンス

このプロジェクトで作成したビルド、検証、パッケージ作成用のコードは MIT ライセンスで提供します。著作権者は `minjungw00` です。フォントとアイコンの著作権表示およびライセンス文書を配布物に同梱しています。 [ビルドコードのライセンス](LICENSE) · [フォントとアイコンのライセンス情報（韓国語）](LICENSES/README.md)
