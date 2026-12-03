
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def ask_gemini(question):
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=question
    )

    return response.text


if __name__ == "__main__":
    answer = ask_gemini(
        "You are a business data analyst. "
        "Explain why sales analysis is important in e-commerce "
        "in 3 simple sentences."
    )

    print("\nGEMINI RESPONSE")
    print("-" * 40)
    print(answer)
