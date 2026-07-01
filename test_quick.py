import requests

base_url = 'http://localhost:8000'

try:
    res = requests.post(f'{base_url}/projects/', json={'name': 'Test', 'description': 'Test'})
    pid = res.json()['id']
    
    res = requests.post(f'{base_url}/constitutions/', json={'project_id': pid, 'objective': 'Test', 'scope': 'Test', 'out_of_scope': 'Test', 'assumptions': [], 'constraints': [], 'risks': [], 'success_metrics': [], 'milestones_plan': [], 'staffing_plan': []})
    cid = res.json()['id']
    
    requests.post(f'{base_url}/constitutions/{cid}/approve')
    
    res = requests.post(f'{base_url}/projects/{pid}/strategy_audit')
    print(res.status_code)
    print(res.text)
except Exception as e:
    print(f'Test failed: {e}')
