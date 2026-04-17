# 実装機能一覧

本ファイルはポモドーロタイマー Web アプリケーションで実装する主要機能（MVP〜拡張）を整理した一覧です。

## コア（必須）
- `create_app(config)`: Flask アプリファクトリ、設定読み込み、拡張登録のエントリポイント
- `Timer` コア: 副作用のないタイマーロジック（start/pause/resume/cancel、状態遷移、残り時間計算）
- `TimeProvider`: `now()` 抽象、`SystemClock` と `FakeClock` 実装（テスト用）
- ローカル永続化: `localStorage` に最小状態（end_ts, state, settings）を保存・復元

## フロントエンド
- `index.html` / `css/style.css`: 基本レイアウトとレスポンシブスタイル
- `static/js/timer.js`: DOM と Timer を結合するコントローラ（開始・一時停止・リセット）
- 設定 UI: ポモドーロ長さ、短休憩、長休憩、音量や通知の設定
- ブラウザ通知・音声: Notification API と短い効果音で開始/終了を通知

## ポモドーロ固有ロジック
- サイクル管理: 短/長休憩切替（例: 4 セッションで長休憩）とセッションカウント管理
- 中断/キャンセル/再開: 中断時の扱い（部分記録 or 未記録）のポリシー実装

## サーバ/API
- `POST /api/session/start`: セッション開始（オプションでサーバ時刻を返す）
- `POST /api/session/complete`: セッション完了（duration 等を受け取り保存）
- `POST /api/session/cancel`: 中断イベントの記録
- `GET /api/stats/today`: 当日の集計（完了数・合計集中時間）
- `GET /api/stats/range`: 期間集計（開始/終了日でフィルタ、CSV 出力オプション）

## 永続化とデータ層
- リポジトリパターン: `sessions` テーブルの抽象リポジトリと SQLAlchemy 実装
- SQLite 開発設定（メモリ可）、本番用に Postgres を想定
- データエクスポート/インポート: CSV/JSON のエクスポートと復元機能

## オフライン・同期
- オフライン同期キュー: ネットワーク不通時に完了イベントをローカルキューに保存、復帰時に再送
- サービスワーカー（オプション）: キャッシュと Background Sync の実装でオフライン耐性を向上
- リアルタイム同期（任意）: Flask-SocketIO による複数端末同期

## ユーザー管理（任意）
- 認証: `Flask-Login` またはトークンベース（JWT）でユーザーを識別
- ユーザー設定保存: サーバ保存または `localStorage` による永続化

## テストと CI
- Python 単体・API テスト: `pytest`, `freezegun`, `pytest-mock` を用いた Timer / API / Repository のテスト
- JS ユニットテスト: Jest/Vitest + jsdom でタイマー ロジックと少量の DOM 結合テスト
- CI: GitHub Actions でテスト、lint、PR ビルドを自動化

## 運用・品質
- ログとエラーハンドリング: 構造化ログ、API の一貫したエラー応答
- ドキュメント: 開発手順、API 仕様、デプロイ手順を `README.md` に記載

---
作成日: 2026-04-17
