# 土壌水分モニタリングシステム
Raspberry Pi を使った土壌水分センサーのモニタリングツールです。
## 機能
- SPI接続の土壌水分センサーから定期的に計測
- Flask製Webダッシュボードでグラフ表示（Chart.js）
- SQLiteにデータを記録
- 水分量が閾値を下回るとGmailでアラート通知
## 使用技術
- Python / Flask
- SQLite
- Chart.js
- Raspberry Pi（SPI）
## セットアップ
```bash
pip install flask
# config.ini にGmailの認証情報を設定
python soil.py
