import subprocess, os, signal, time, sys

# 1. Kill all python.exe processes that might be uvicorn
print("Killing python processes...")
result = subprocess.run(
    ["powershell", "-Command",
     "Get-Process python | Where-Object {$_.Id -ne $PID} | Stop-Process -Force -ErrorAction SilentlyContinue; Write-Output 'done'"],
    capture_output=True, text=True
)
print("Kill result:", result.stdout.strip())

# 2. Wait for port to be freed
time.sleep(3)

# 3. Start uvicorn
print("Starting uvicorn...")
os.chdir(r"C:\Users\card\WorkBuddy\2026-06-25-11-48-12\wechat-platform")
proc = subprocess.Popen(
    [sys.executable, "-m", "uvicorn", "main:app", "--reload", "--host", "0.0.0.0", "--port", "8080"],
    stdout=open("uvicorn.log", "a"),
    stderr=subprocess.STDOUT
)
print(f"Started uvicorn, PID={proc.pid}")
time.sleep(4)

# 4. Test
import urllib.request
try:
    r = urllib.request.urlopen("http://127.0.0.1:8080/api/_test")
    print("Test endpoint:", r.read().decode())
except Exception as e:
    print("Test failed:", e)
