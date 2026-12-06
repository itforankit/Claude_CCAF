import os

import anthropic

api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    raise RuntimeError(
        "ANTHROPIC_API_KEY is not set. Export it in your terminal or add it to ~/.zshrc."
    )


client = anthropic.Anthropic()
# The SDK automatically reads ANTHROPIC_API_KEY from the environment
# No need to pass the key manually

response = client.messages.create(
    model="claude-haiku-4-5",
    max_tokens=100,
    messages=[
        {"role": "user", "content": "Say hello in one word."}
    ]
)

print(response.content[0].text)  # Should print: Hello




# source ~/.zshrc
# python3 -c 'import os; k=os.getenv("ANTHROPIC_API_KEY", ""); print("set:", bool(k), "Anthropic-style prefix:", k.startswith("sk-ant-"), "length:", len(k), "has surrounding whitespace:", k != k.strip())'

