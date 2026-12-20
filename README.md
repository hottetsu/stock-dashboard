# 株スクリーニング・ダッシュボード（静的版）

Muse上のダッシュボードの読み取り専用スナップショットです。GitHub Pagesで公開し、日常的にはブラウザ（またはNotionへの埋め込み）で見ます。

## ファイル

- `index.html` — 単一ファイル版（CSS/JS/データ埋め込み、外部CDNなし）。タブ構成: ダッシュボード（親ページ: マクロ／セクターのハイライト、予定表簡略版、フラグ代表10銘柄）／マクロ／セクター／予定表／スクリーニング／フラグ検証
- `data.json` — 埋め込みデータの元（dashboard / backtest）
- `build_static.py` — `data.json` から `index.html` を再生成するスクリプト
- `moomoo_ids.json` — ティッカー→moomoo stockId。moomooリンクをアプリで開ける landing 形式（`https://www.moomoo.com/landing?scheme=ftmm%3A%2F%2Fquote%2FstockDetail%2F{stockId}%2F1`）にするために使う。IDがない銘柄は従来のWebリンクにフォールバック
- `fetch_moomoo_ids.py` — `data.json` 内の全ティッカーの stockId を moomoo 銘柄ページから取得して `moomoo_ids.json` を更新する（既存分は再取得せず、新規銘柄だけ追加取得）

## 更新方法

1. Muse側でダッシュボードを更新し、`getdashboard` / `getbacktest` の結果を `data.json` の形（`generatedAt` / `dashboard` / `backtest`）で保存する
2. `python3 fetch_moomoo_ids.py` を実行して新規銘柄の stockId を追加取得する
3. `python3 build_static.py` を実行して `index.html` を再生成する
4. `index.html` と `data.json`（と `moomoo_ids.json`）をこのリポジトリへpushする（GitHub Pagesが自動で反映）

毎朝の自動更新では、Muse側のスケジュールが上記を自動で行います。

## 省略した機能

- 候補のメモ・ステータス変更、銘柄追加／削除、moomoo確認済みチェック（書き込み全般）
- チャートの期間切替（1週間／1か月／3か月）と四本値表示（ミニチャートは直近30日のローソク足）
- 再検証ボタン、更新ボタン

## 注意

- 指数は連動ETF、恐怖指数はVIX短期先物ETF（VIXY）で代替表示
- 攻め時フラグ・点火前スコア・投げ売り反転フラグ（2段階: 確認待ち→点灯）は推定／代替指標。最終確認はmoomooで行う。スクリーニングタブ冒頭に投げ売り反転の専用セクションと点火前スコアの目安凡例あり
- 投資助言ではありません
