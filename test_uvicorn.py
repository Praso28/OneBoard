import subprocess
import time
import requests

# Start uvicorn
print('Starting uvicorn...')
process = subprocess.Popen(['uvicorn', 'main:app', '--host', '127.0.0.1', '--port', '8005'], cwd='f:\\D_backup\\Work\\OneBoard\\backend', stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

time.sleep(3) # Wait for it to start

# Run test
print('Running test...')
try:
    res = requests.post('http://127.0.0.1:8005/projects/', json={'name': 'Test', 'description': 'Test'})
    pid = res.json()['id']
    
    res = requests.post('http://127.0.0.1:8005/constitutions/', json={'project_id': pid, 'objective': 'Test', 'scope': 'Test', 'out_of_scope': 'Test', 'assumptions': [], 'constraints': [], 'risks': [], 'success_metrics': [], 'milestones_plan': [], 'staffing_plan': []})
    cid = res.json()['id']
    
    requests.post(f'http://127.0.0.1:8005/constitutions/{cid}/approve')
    
    print('Testing strategy_audit...')
    res = requests.post(f'http://127.0.0.1:8005/projects/{pid}/strategy_audit')
    print(res.status_code)
except Exception as e:
    print(f'Test failed: {e}')

print('Stopping uvicorn...')
process.terminate()
time.sleep(1)
out, _ = process.communicate()
print('--- UVICORN LOGS ---')
print(out)
