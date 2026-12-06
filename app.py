import sys

from agent import search

if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "free Gemini credits"
    for d in search(q):
        print(f"- {d['title']} ({d['provider']}, {d['amount']})")
        print(f"  {d['summary']}")
