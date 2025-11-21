# Py Job Manager

WindowsでPythonの機械学習ジョブを順番に実行するための簡易ジョブキューです。SQLiteでキューを永続化し、ワーカーは常駐プロセスとしてPending状態のジョブを先頭から順に処理します。各ジョブは独自のPython仮想環境を指定でき、成功/失敗時にはログ出力とWindowsトースト通知（win10toastが利用可能な環境のみ）または標準ログによる通知を行います。

## 主な特徴

- SQLiteベースの永続キュー。ワーカーが停止してもジョブは失われません。
- Pending → Running → Success/Failed のステータス管理。
- 各ジョブは任意の仮想環境（`--venv`）と作業ディレクトリ（`--workdir`）を指定可能。
- 実行ログは`logs/`配下に自動保存。失敗時はエラー内容をデータベースに格納。
- Windows環境では `win10toast` がインストールされていればトースト通知を表示。その他の環境ではログに通知を記録します。
- 実行中でも `add` コマンドで新しいジョブをキューに追加できます。

## 使い方

1. 依存関係のインストール（任意）。Windowsでトースト通知を使う場合のみ:

   ```powershell
   pip install win10toast
   ```

2. 任意の場所でプロジェクトをクローンし、ジョブキューを初期化します。初回実行時に`data/job_queue.db`と`logs/`が自動作成されます。

3. ジョブの追加:

   ```powershell
   python -m job_manager --db data/job_queue.db --logs-dir logs add \
       "train-cifar" "python train.py --epochs 10" \
       --venv C:\path\to\venv --workdir C:\projects\ml
   ```

4. ワーカーの起動（継続的にジョブを処理）:

   ```powershell
   python -m job_manager --db data/job_queue.db --logs-dir logs worker --poll 3
   ```

   ワーカーはPendingのジョブが無い場合`--poll`秒待ってから再確認します。ジョブは順番に実行され、完了/失敗時には通知が行われます。

5. ジョブ一覧の確認:

   ```powershell
   python -m job_manager list --limit 20
   ```

## フォルダ構成

```
job_manager/
├── cli.py          # CLIエントリポイント
├── db.py           # SQLiteラッパー
├── manager.py      # ジョブのCRUDと状態管理
├── models.py       # Jobデータモデル
├── notifier.py     # 通知サービス（トースト + ログ）
├── runner.py       # ワーカー/ジョブ実行ループ
└── __main__.py     # `python -m job_manager`を可能にする
```

## 運用のヒント

- 複数のワーカーを同時に起動すると同じジョブを重複実行する可能性があるため、基本的には単一ワーカーでの運用を想定しています。
- 失敗したジョブはステータス`failed`として残ります。再実行したい場合は同じコマンドで新しいジョブを追加してください。
- ログファイルは容量が増えやすいため、定期的なアーカイブ/削除をおすすめします。
