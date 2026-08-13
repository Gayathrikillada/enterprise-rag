import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

with open("data/company_policy.txt", "r") as file:
    document = file.read()

question = input("Ask a question: ")

prompt = f"""
You are a company assistant.

Answer the user's question ONLY using the company document below.

Company document:
{document}

User question:
{question}

If the answer is not present in the document, say:
"I don't have that information in the company documents."
"""

response = client.chat.completions.create(
    model="llama-3.1-8b-instant",
    messages=[
        {
            "role": "user",
            "content": prompt
        }
    ],
    temperature=0
)

print("\nAI:", response.choices[0].message.content)