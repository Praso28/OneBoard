import requests
import json
import time

base_url = 'http://localhost:8000'

def test_flow():
    print('Testing flow...')
    try:
        # Create a test project
        res = requests.post(f'{base_url}/projects/', json={'name': 'Test Project', 'description': 'Test'})
        res.raise_for_status()
        project_id = res.json()['id']
        print(f'Created project {project_id}')

        # 1. Create Constitution
        const_data = {
            'project_id': project_id,
            'objective': 'Test',
            'scope': 'Test',
            'out_of_scope': 'Test',
            'assumptions': [],
            'constraints': [],
            'risks': [],
            'success_metrics': [],
            'milestones_plan': [],
            'staffing_plan': []
        }
        res = requests.post(f'{base_url}/constitutions/', json=const_data)
        res.raise_for_status()
        const_id = res.json()['id']
        print(f'Created constitution {const_id}')

        # 2. Approve Constitution
        res = requests.post(f'{base_url}/constitutions/{const_id}/approve')
        res.raise_for_status()
        print('Approved constitution')

        # 3. Strategy Audit
        print('Running strategy_audit...')
        start_time = time.time()
        res = requests.post(f'{base_url}/projects/{project_id}/strategy_audit', timeout=300)
        res.raise_for_status()
        print(f'strategy_audit done in {time.time() - start_time}s')

        # 4. Generate Plan
        print('Running plan...')
        res = requests.post(f'{base_url}/projects/{project_id}/plan', timeout=300)
        res.raise_for_status()
        print('Plan done')

    except Exception as e:
        print(f'Error: {e}')
        if hasattr(e, 'response') and e.response is not None:
            print(f'Response detail: {e.response.text}')

test_flow()
