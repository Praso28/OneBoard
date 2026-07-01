import argparse
import asyncio
import os
import sys

# Ensure backend directory is in path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from orchestrator import nats_worker_loop

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="OneBoard Worker Service")
    parser.add_argument("--role", type=str, required=True, help="Agent role (e.g. 'Software Engineer')")
    args = parser.parse_args()
    
    print(f"Starting Worker Service for Role: {args.role}")
    asyncio.run(nats_worker_loop(args.role))
