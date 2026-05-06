"""
Entry point — interactive CLI chat loop with the LangChain AI agent.
Run:  python main.py
"""

from agent import build_agent, run_agent, clear_memory, DEFAULT_THREAD_ID


def main():
    print("=" * 60)
    print("  LangChain AI Agent (powered by Groq)")
    print("  Type 'exit' or 'quit' to stop")
    print("  Type 'clear' to reset conversation memory")
    print("=" * 60)
    print()

    agent = build_agent()
    thread_id = DEFAULT_THREAD_ID

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        if user_input.lower() in ("exit", "quit"):
            print("Goodbye!")
            break

        if user_input.lower() == "clear":
            clear_memory(agent, thread_id)
            print("Memory cleared.\n")
            continue

        print()
        try:
            result = run_agent(agent, user_input, thread_id)

            # Show tool steps
            for step in result.get("steps", []):
                print(f"  [Tool: {step['tool']}] → {step['output'][:120]}")

            print(f"\nAgent: {result['output']}\n")
        except Exception as e:
            print(f"\n[Error] {e}\n")


if __name__ == "__main__":
    main()
