# st-bragg

結晶面によるX線回折を可視化するStreamlitアプリケーションです。

## 起動方法

依存関係をインストールして、プロジェクトルートから実行します。

```bash
uv sync
uv run streamlit run app.py
```

サイドバーで格子面間隔、波長、入射角を変更できます。`d=8.00`、`λ=5.00`では、
回折条件（約`18.2°`）と非回折条件（`9.0°`）の入射角プリセットを選択できます。
合成波は常に表示されます。回折条件、光路差、波長との比も確認できます。
「アニメーション再生」を押すと、波が結晶面を進みます。

## 画面例

アニメーション位置を40にしたときの表示例です。

![回折アニメーションの画面例](docs/screenshot.png)

## テスト

```bash
uv run python -m unittest discover -s tests -v
```

## ライセンス

MIT License

## ディレクトリ構成

```text
.
├── app.py                    # Streamlitの起動エントリーポイント
├── src/st_bragg/app.py       # アプリケーション本体
├── tests/test_app.py         # 数値計算・描画の自動テスト
├── docs/screenshot.png       # README掲載用の画面例
├── reference/matlab/         # 移植元のMATLABコード
├── pyproject.toml            # プロジェクト定義・依存関係
└── uv.lock                  # 依存関係の固定
```