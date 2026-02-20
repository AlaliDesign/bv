@echo off
start /min streamlit run app.py --headless true
timeout /t 5
start chrome --app=http://localhost:8501