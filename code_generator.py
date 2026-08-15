import os
from groq import Groq

API_KEY = os.environ.get("GROQ_API_KEY", "")
client = Groq(api_key=API_KEY) if API_KEY else None


WORKSPACE = os.path.join(os.getcwd(), "generated_projects")
os.makedirs(WORKSPACE, exist_ok=True)


def generate_python(project_name):

    prompt = f"""
You are an expert Python developer.

Write a complete Python program for:

{project_name}

Rules:
- Return ONLY Python code.
- No markdown.
- No explanations.
- Use only the standard library unless absolutely necessary.
- The code must be runnable.
"""

    try:

        response = client.chat.completions.create(

            model="llama-3.1-8b-instant",

            messages=[
                {
                    "role": "system",
                    "content": "You generate clean Python programs."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.4,
            max_tokens=3000
        )

        code = response.choices[0].message.content.strip()

        # Remove markdown if the model returns it
        if code.startswith("```"):
            lines = code.splitlines()

            if lines[0].startswith("```"):
                lines = lines[1:]

            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]

            code = "\n".join(lines)

        filename = (
            project_name
            .lower()
            .replace(" ", "_")
            + ".py"
        )

        filepath = os.path.join(
            WORKSPACE,
            filename
        )

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(code)

        return filepath

    except Exception as e:

        print(e)

        return None