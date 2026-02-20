import webview
import subprocess
import time
import os
import sys
import socket

# وظيفة ذكية للفحص: هل البرنامج (Streamlit) بدأ العمل فعلاً؟
def is_server_ready(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) == 0

# 1. تشغيل السيرفر في الخلفية على منفذ جديد 8505 (لتجنب التعارض)
proc = subprocess.Popen(['streamlit', 'run', 'app.py', '--headless', 'true', '--server.port', '8505'])

# 2. إنشاء النافذة (ستكون فارغة في البداية حتى يجهز السيرفر)
window = webview.create_window('نظام مكتب أبو فيصل العقاري الذكي', 'http://localhost:8505', width=1280, height=800)

# 3. وظيفة الانتظار الذكي
def start_logic(window):
    # سيظل البرنامج يفحص كل ثانية حتى يجد السيرفر قد اشتغل
    while not is_server_ready(8505):
        time.sleep(1)
    # بمجرد أن يجهز، يفتح الرابط تلقائياً داخل النافذة
    window.load_url('http://localhost:8505')

def on_closed():
    proc.terminate()
    sys.exit()

window.events.closed += on_closed

# تشغيل التطبيق مع تمرير وظيفة الفحص
webview.start(start_logic, window)