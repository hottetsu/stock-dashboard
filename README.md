# 株スクリーニング・ダッシュボード（静的版）

Muse上のダッシュボードの読み取り専用スナップショットです。GitHub Pagesで公開し、日常的にはブラウザ（またはNotionへの埋め込み）で見ます。

## ファイル

- `index.html` — 単一ファイル版（CSS/JS/データ埋め込み、外部CDNなし）。タブは「ダッシュボード」「スクリーニング」の2つ
  - ダッシュボード: マクロ／セクターのハイライト行リスト（名称・線チャート・数値・変化率）、予定表簡略版（2列×7行）、フラグ代表10銘柄。各項目クリックで詳細モーダル（ローソク足チャート、セクターは時価総額上位3社＋直近1週間上昇上位3社、予定表はその日の詳細）
  - チャート期間はデフォルト1か月、3か月・12か月を選択可で画面内連動。スライダーなし
  - スクリーニング: 投げ売り反転セクション、点火前スコア凡例、候補カード（決算・異常コール根拠・各フラグバッジ）、各フラグのフィルタ、フラグ検証をタブ内に統合。候補カードの「チャート・詳細」／銘柄名タップで銘柄詳細モーダル（ローソク足チャート・決算・各フラグ根拠・異常コール根拠・moomooリンク）が開く。OHLC未取得銘柄はチャート欄に未取得と表示
  - モーダルは階層管理（スタック）: セクター詳細→銘柄詳細と開いた場合、戻るボタン・閉じる・背景タップ・Escのいずれも1階層だけ閉じて前のモーダルに戻る
- `data.json` — 埋め込みデータの元（dashboard / backtest）
- `build_static.py` — `data.json` から `index.html` を再生成するスクリプト（埋め込み時に series を配列形式へ、候補銘柄OHLC（candidateSeries）を差分varint+base64へ圧縮）
- `moomoo_ids.json` — ティッカー→moomoo stockId。moomooリンクをアプリで開ける landing 形式（`https://www.moomoo.com/landing?scheme=ftmm%3A%2F%2Fquote%2FstockDetail%2F{stockId}%2F1`）にするために使う。IDがない銘柄は従来のWebリンクにフォールバック
- `fetch_moomoo_ids.py` — `data.json` 内の全ティッカー（候補・セクター構成銘柄・検証銘柄）の stockId を moomoo 銘柄ページから取得して `moomoo_ids.json` を更新する（既存分は再取得せず、新規銘柄だけ追加取得）

## 更新方法

1. Muse側でダッシュボードを更新し、`getdashboard` / `getbacktest` の結果を `data.json` の形（`generatedAt` / `dashboard` / `backtest`）で保存する
2. `python3 fetch_moomoo_ids.py` を実行して新規銘柄の stockId を追加取得する
3. `python3 build_static.py` を実行して `index.html` を再生成する
4. `index.html` と `data.json`（と `moomoo_ids.json`）をこのリポジトリへpushする（GitHub Pagesが自動で反映）

朝7時・夜8時の自動更新では、Muse側のスケジュールが上記を自動で行います。

## 省略した機能

- 候補のメモ・ステータス変更、銘柄追加／削除、moomoo確認済みチェック（書き込み全般）
- 再検証ボタン、更新ボタン

## 注意

- 指数は連動ETF、恐怖指数はVIX短期先物ETF（VIXY）で代替表示
- 攻め時フラグ・点火前スコア・投げ売り反転フラグ（2段階: 確認待ち→点灯）・異常コール推定（確認優先度の上位30銘柄のみ自動取得、対象外・取得不可は明示）は推定／代替指標。最終確認はmoomooで行う
- 投資助言ではありません
