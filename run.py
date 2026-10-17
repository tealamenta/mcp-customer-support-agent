#!/usr/bin/env python3
"""
MCP Customer Support Agent

Usage:
    python run.py demo      # Interactive demo
    python run.py seed      # Seed database
    python run.py index     # Index knowledge base
    python run.py api       # Start API server
"""

import argparse
import os


def demo():
    from mcp_agent.agent.orchestrator import create_agent

    print("=" * 60)
    print("MCP CUSTOMER SUPPORT AGENT - DEMO")
    print("=" * 60)
    print("Type 'quit' to exit\n")
    print("Example queries:")
    print("  - What's the status of order #5?")
    print("  - I want a refund for order #14")
    print("  - Cancel my order #2")
    print("  - What's your return policy?")
    print("=" * 60)

    agent = create_agent()

    while True:
        try:
            message = input("\nYou: ").strip()
            if message.lower() in ["quit", "exit", "q"]:
                break
            if not message:
                continue

            response = agent.process(message)
            print(f"\nAgent [{response.intent.value}]:\n{response.response}")

            if response.actions_taken:
                print(f"\n[Actions: {response.actions_taken}]")

        except KeyboardInterrupt:
            break

    print("\nGoodbye!")


def seed():
    from mcp_agent.database.seed import seed_database

    print("Seeding database...")
    seed_database()
    print("Done!")


def index():
    from mcp_agent.rag.knowledge_base import KnowledgeBase

    print("Indexing knowledge base (downloads the embedding model on first run)...")
    kb = KnowledgeBase()
    kb.load()
    kb.index_documents()
    print("Done!")


def api():
    import uvicorn

    from mcp_agent.config.settings import CONFIG

    print("=" * 60)
    print("MCP CUSTOMER SUPPORT API")
    print("=" * 60)
    print(f"URL: http://localhost:{CONFIG.api_port}")
    print(f"Docs: http://localhost:{CONFIG.api_port}/docs")
    print("=" * 60)
    reload = os.getenv("API_RELOAD", "0") == "1"
    uvicorn.run("mcp_agent.api.app:app", host=CONFIG.api_host, port=CONFIG.api_port, reload=reload)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MCP Customer Support Agent")
    parser.add_argument("command", choices=["demo", "seed", "index", "api"])
    args = parser.parse_args()

    commands = {
        "demo": demo,
        "seed": seed,
        "index": index,
        "api": api,
    }

    commands[args.command]()
