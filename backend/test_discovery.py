import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.discovery import DiscoveryAgent

if __name__ == "__main__":
    agent = DiscoveryAgent()
    goal = "build a RAG for prescriptions\n"
    history = [{"role": "board", "content": "build a RAG for prescriptions\n"}]
    response = agent.process_intent(goal, history)
    print("Agent Response:")
    print(response)
