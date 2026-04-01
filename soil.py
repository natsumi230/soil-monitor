from flask import Flask
import spidev
import sqlite3
import smtplib
import time
from datetime import datetime
from email.mime.text import MIMEText
app = Flask(__name__)
spi = spidev.SpiDev()
spi.open(0, 0)
spi.max_speed_hz = 1350000
spi.mode = 0
GMAIL_ADDRESS = "lkn31bm@gmail.com"
GMAIL_APP_PASSWORD = "uksw zxxq qoob pyaf"
NOTIFY_TO = "lkn31bm@gmail.com"  # 自分宛でOK
THRESHOLD = 600
last_alert_time = 0
def init_db():
   conn = sqlite3.connect('soil.db')
   conn.execute('''CREATE TABLE IF NOT EXISTS readings
                   (id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT,
                    value INTEGER)''')
   conn.commit()
   conn.close()
def read_adc(ch):
   r = spi.xfer2([1, (8+ch)<<4, 0])
   return ((r[1]&3)<<8) + r[2]
def save_reading(val):
   conn = sqlite3.connect('soil.db')
   conn.execute('INSERT INTO readings (timestamp, value) VALUES (?, ?)',
                (datetime.now().strftime('%H:%M:%S'), val))
   conn.commit()
   conn.close()
def get_readings():
   conn = sqlite3.connect('soil.db')
   rows = conn.execute('SELECT timestamp, value FROM readings ORDER BY id DESC LIMIT 20').fetchall()
   conn.close()
   return list(reversed(rows))
def send_email(val):
   global last_alert_time
   now = time.time()
   if now - last_alert_time < 1800:  # 30分以内は連投しない
       return
   msg = MIMEText(f"土壌湿度が低下しています！\n現在の値: {val}\n（閾値: {THRESHOLD}）")
   msg["Subject"] = "⚠️ 土壌湿度アラート"
   msg["From"] = GMAIL_ADDRESS
   msg["To"] = NOTIFY_TO
   with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
       smtp.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
       smtp.send_message(msg)
   last_alert_time = now
@app.route("/")
def index():
   val = read_adc(0)
   save_reading(val)
   if val < THRESHOLD:
       send_email(val)
   rows = get_readings()
   labels = [r[0] for r in rows]
   values = [r[1] for r in rows]
   alert_html = f'<p style="color:red">⚠️ 水分が少ないです！（{val}）</p>' if val < THRESHOLD else ''
   return f"""
<html>
<head>
<meta http-equiv="refresh" content="5">
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body>
<h1>Soil Moisture: {val}</h1>
   {alert_html}
<canvas id="chart" width="600" height="300"></canvas>
<script>
   new Chart(document.getElementById('chart'), {{
       type: 'line',
       data: {{
           labels: {labels},
           datasets: [{{
               label: 'Soil Moisture',
               data: {values},
               borderColor: 'green',
               tension: 0.1
           }}]
       }}
   }});
</script>
</body>
</html>
   """
init_db()
app.run(host="0.0.0.0", port=5000)