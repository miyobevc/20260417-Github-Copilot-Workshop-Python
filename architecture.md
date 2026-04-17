# ポモドーロタイマー Web アプリケーション — アーキテクチャ案

## 概要
- クライアント主導のタイマー表示と制御（HTML/CSS/JS）を中心に据え、サーバー（Flask）は統計保存・同期・認証・APIを担当する構成。
- 最小実装はクライアント側で正確な計測を行い、完了イベントのみサーバーに送信して永続化する方式。

## 目的と設計方針
- 単体テストを容易にするため責務を明確に分離する（タイマーコア、時刻プロバイダ、ストレージ、APIハンドラ）。
- `create_app(config)` パターンと依存注入でテスト時に外部依存を差し替えられるようにする。
- 副作用のあるコードはインタフェース／アダプタ経由にし、純粋関数や軽量クラスでロジックを実装する。

## 技術スタック（推奨）
- バックエンド: Python + Flask（`create_app` ファクトリ）
- DB: 開発は `SQLite`（メモリ可）、本番は `Postgres`
- リアルタイム（任意）: Flask-SocketIO + eventlet/gevent
- フロント: HTML5, CSS (変数ベーステーマ), バニラJS（ロジック分離で Jest/Vitest テスト）
- デプロイ: gunicorn + nginx

## 提案フォルダ構成
- `1.pomodoro/`
  - `app.py` — Flask エントリ（`create_app`）
  - `timer/`
    - `core.py` — `Timer`（純粋ロジック）
    - `clock.py` — `TimeProvider` 抽象と `SystemClock`/`FakeClock`
  - `storage/`
    - `repository.py` — リポジトリインタフェースと SQLAlchemy 実装
  - `templates/`
    - `index.html` — メイン UI
  - `static/`
    - `css/style.css`
    - `js/timer.js` — DOM 操作は薄く、ロジックは `timer/core` を呼ぶ
  - `requirements.txt`
  - `tests/` — `pytest` テスト群

## データモデル（概略）
- `sessions` テーブル
  - `id`, `user_id` (nullable), `start_ts`, `end_ts`, `duration_sec`, `completed`, `created_at`
- ユーザー機能を導入する場合は `users` テーブルを追加。

## API（REST）
- `POST /api/session/start` — セッション開始（オプションでサーバー時刻返却）
- `POST /api/session/complete` — セッション完了（duration 等を送信）
- `POST /api/session/cancel` — 中断
- `GET /api/stats/today` — 当日の集計（完了数・合計集中時間）
- `GET /api/stats/range` — 期間集計

## タイマー実装の要点（テスト重視）
- Timer コアは副作用を持たない設計にし、残り時間計算・状態遷移を関数/クラスで表現する。
- 時計は `TimeProvider` 抽象を用意し、`now()` を注入することでテストで時間を固定／進められる。
- 表示更新は `requestAnimationFrame` または 1 秒刻みの更新だが、内部は `end_ts - now()` を基に補正する。
- ブラウザリロードやタブ切替対応のために `localStorage` 経由で最小状態（end_ts, state）を保存。アクセスは `storage` アダプタを通す。

## テスト戦略
- Python: `pytest`, `pytest-mock`, `freezegun`（または `FakeClock`）、テスト用 DB は SQLite メモリ or トランザクション巻き戻し。
- Flask: `create_app()` を使い `app.test_client()` で API テストを実行。
- JS: ロジックはユニットテスト（Jest/Vitest + jsdom）、DOM 結合部分は少量の統合テスト。
- CI: GitHub Actions でユニットテストと lint を自動化。

## 依存注入と分離（テストしやすさ）
- DB セッション、TimeProvider、外部 API クライアントは `create_app` から注入可能にする。
- リポジトリパターンを使い、データアクセスをモック化できるようにする。
- グローバル状態やモジュールレベルのシングルトンは避ける。

## オフライン対応と同期
- 最小実装は「完了時のみサーバーへ記録」。オフライン時はローカルにキューし、復帰時に再送する戦略を推奨。
- 複数端末で同期が必要なら `Flask-SocketIO` でセッション状態をブロードキャストする。

## 運用・セキュリティ
- 環境変数管理（シークレット、DB URL）
- 認証は最初は任意。必要なら `Flask-Login` / OAuth を検討。
- ログとエラーハンドリングを整備する。

## 優先実装順（短期→中期）
1. `create_app()` 化、`Timer` と `TimeProvider` の分離（テスト効果が高い）
2. API と `repository` 抽象を実装して完了記録と当日集計を整備
3. フロントのタイマーUI実装と JS ロジックのユニットテスト導入
4. 必要に応じてリアルタイム同期、ユーザー認証を追加

---
作成: このリポジトリのアーキテクチャ案（テスト容易性を重視）
