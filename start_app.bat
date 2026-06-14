
cd /d C:\Users\artur\Desktop\proof-registry
start "Proof Registry Server" cmd /k "cd /d C:\Users\artur\Desktop\proof-registry && proof-registry-env\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"
timeout /t 3 /nobreak >nul
start msedge --new-window http://127.0.0.1:8000