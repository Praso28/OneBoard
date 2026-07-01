import requests
import time
import os

API_URL = 'http://localhost:8000'

def run_test():
    print("1. Creating Project...")
    res = requests.post(f"{API_URL}/projects/", json={
        "name": "Spiderman Web",
        "description": "A simple static website page with a Spiderman theme"
    })
    res.raise_for_status()
    project = res.json()
    project_id = project['id']
    print(f"Project created with ID: {project_id}")

    print("2. Creating Constitution...")
    const_payload = {
        "project_id": project_id,
        "objective": "Create a simple static website page with a Spiderman theme.",
        "scope": "Develop index.html and styles.css focusing on a Spiderman theme.",
        "out_of_scope": "No backend servers or complex databases.",
        "assumptions": [],
        "constraints": ["Must use standard HTML/CSS"],
        "risks": [],
        "success_metrics": ["Page loads cleanly and has clear Spiderman aesthetic"],
        "milestones_plan": [],
        "staffing_plan": []
    }
    res = requests.post(f"{API_URL}/constitutions/", json=const_payload)
    res.raise_for_status()
    constitution_id = res.json()['id']
    print(f"Constitution created with ID: {constitution_id}")

    print("3. Approving Constitution...")
    requests.post(f"{API_URL}/constitutions/{constitution_id}/approve").raise_for_status()

    print("4. Running Strategy and Audit...")
    res = requests.post(f"{API_URL}/projects/{project_id}/strategy_audit")
    res.raise_for_status()
    audit_data = res.json().get('audit', {})
    if not audit_data.get('approved', True):
        print("Audit Rejected! (Negotiation failed)")
        return
    print("Strategy Approved!")

    print("5. Generating Plan & Dispatching Tasks...")
    res = requests.post(f"{API_URL}/projects/{project_id}/plan")
    res.raise_for_status()
    print("Plan generated!")

    print("6. Monitoring Execution...")
    while True:
        res = requests.get(f"{API_URL}/projects/{project_id}/dashboard")
        res.raise_for_status()
        data = res.json()
        tasks = data.get('active_tasks', [])
        
        if not tasks:
            print("No active tasks found yet...")
        else:
            all_done = True
            print("--- Task Status ---")
            for t in tasks:
                print(f"[{t['status']}] {t['assigned_agent']}: {t['instruction'][:50]}...")
                if t['status'] not in ('completed', 'failed'):
                    all_done = False
            
            if all_done:
                print("All tasks finished!")
                break
        
        time.sleep(5)
        
    print("\nWorkflow Complete! Checking workspace...")
    ws_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend', 'workspaces', f'project_{project_id}')
    for root, dirs, files in os.walk(ws_dir):
        if '.git' in root: continue
        for f in files:
            print(f"File generated: {os.path.join(root, f)}")

if __name__ == '__main__':
    run_test()
