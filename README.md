# Orca echo keymap renderer

Keychron Launcher の Orca echo JP（875824269）用 JSON を読み、レイヤー別の SVG を `keymap/` に生成します。Python 3.10 以上、外部パッケージ不要です。

## GitHub Actions

呼び出し側の README.md に次の行を追加してください。マーカーの外側は保持されます。

```md
<!-- keymap:start -->
<!-- keymap:end -->
```

```yaml
steps:
  - uses: actions/checkout@v6
  - uses: tererun/orca-echo-keymap-renderer@v1
    with:
      config: 'Keymap-Orca echo JP.json'
```

この Action はファイルの生成のみを行います。コミットや push は呼び出し側で設定してください。

## CLI

Config リポジトリのルートで `python3 ../orca-echo-keymap-renderer/scripts/render.py "Keymap-Orca echo JP.json"` を実行します。

## 開発

レンダラーのルートで `python3 -m unittest discover -s scripts` を実行します。`scripts/layout.json` は `[ [row, col], x, y, 幅, 高さ, 回転角度 ]` 形式で、ホイールとトラックボールは座標ペアが `null` です。
