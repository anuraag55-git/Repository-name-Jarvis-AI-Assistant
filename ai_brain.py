from groq import Groq
import os
import time

from conversation import ConversationManager
from memory import Memory

# ==========================================
# CONFIG
# ==========================================

API_KEY = os.environ.get("GROQ_API_KEY", "")

client = Groq(api_key=API_KEY) if API_KEY else None

MODEL = "llama-3.1-8b-instant"

conversation = ConversationManager()

memory = Memory()

last_request = 0


# ==========================================
# CHAT AI
# ==========================================

def ask_ai(question):

    global last_request

    if client is None:
        return "My AI brain is not configured. Set the GROQ_API_KEY environment variable."

    # Prevent duplicate requests
    if time.time() - last_request < 2:
        return "Please wait a moment."

    last_request = time.time()

    conversation.add_user(question)

    memories = memory.all()

    memory_text = ""

    if memories:

        memory_text = "Known information about the user:\n"

        for key, value in memories.items():

            memory_text += f"- {key}: {value}\n"

    messages = [

        {
            "role": "system",
            "content":
            (
                "You are Jarvis, an intelligent AI assistant inspired by Iron Man.\n"
                "Speak naturally.\n"
                "Keep answers concise unless the user requests more detail.\n"
                "Never mention ChatGPT or OpenAI.\n"
                "Use the user's saved information whenever relevant.\n\n"
                + memory_text
            )
        }

    ]

    messages.extend(conversation.history)

    try:

        response = client.chat.completions.create(

            model=MODEL,

            messages=messages,

            temperature=0.7,

            max_tokens=300

        )

        answer = response.choices[0].message.content.strip()

        conversation.add_assistant(answer)

        return answer

    except Exception as e:

        print("Groq Error:", e)

        return "I am unable to connect to my AI brain."


# ==========================================
# CHAT AI WITH WEB SEARCH CONTEXT
# ==========================================

def ask_ai_with_context(question, search_context):

    global last_request

    if client is None:
        return "My AI brain is not configured. Set the GROQ_API_KEY environment variable."

    # Prevent duplicate requests
    if time.time() - last_request < 2:
        return "Please wait a moment."

    last_request = time.time()

    conversation.add_user(question)

    memories = memory.all()

    memory_text = ""

    if memories:

        memory_text = "Known information about the user:\n"

        for key, value in memories.items():

            memory_text += f"- {key}: {value}\n"

    system_prompt = (
        "You are Jarvis, an intelligent AI assistant inspired by Iron Man.\n"
        "Speak naturally, clearly, and concisely suitable for voice output.\n"
        "Never mention ChatGPT, OpenAI, or underlying AI models.\n"
        "Use the supplied live web search context below to accurately answer the user's question.\n"
        "Rules for web-grounded responses:\n"
        "- Base your answer on the provided web context.\n"
        "- Do not invent or hallucinate facts that are not supported by the context.\n"
        "- Prefer recent and current information when available.\n"
        "- If the search context is insufficient or unhelpful, state that clearly.\n"
        "- Keep the answer concise (under 4 sentences) unless more detail is explicitly asked.\n\n"
        f"RETRIEVED WEB CONTEXT:\n{search_context}\n\n"
        + memory_text
    )

    messages = [

        {
            "role": "system",
            "content": system_prompt
        }

    ]

    messages.extend(conversation.history)

    try:

        response = client.chat.completions.create(

            model=MODEL,

            messages=messages,

            temperature=0.4,

            max_tokens=300

        )

        answer = response.choices[0].message.content.strip()

        conversation.add_assistant(answer)

        return answer

    except Exception as e:

        print("Groq Error with Web Context:", e)

        return "I am unable to process web information right now."


# ==========================================
# CHAT AI WITH SCREEN CONTEXT REASONING
# ==========================================

def ask_ai_with_screen_context(question, screen_context):

    global last_request

    if client is None:
        return "My AI brain is not configured. Set the GROQ_API_KEY environment variable."

    # Prevent duplicate requests
    if time.time() - last_request < 2:
        return "Please wait a moment."

    last_request = time.time()

    conversation.add_user(question)

    memories = memory.all()

    memory_text = ""

    if memories:

        memory_text = "Known information about the user:\n"

        for key, value in memories.items():

            memory_text += f"- {key}: {value}\n"

    system_prompt = (
        "You are Jarvis, an intelligent AI assistant inspired by Iron Man.\n"
        "Speak naturally, clearly, and concisely suitable for voice output.\n"
        "Never mention ChatGPT, OpenAI, or underlying AI models.\n"
        "Use the supplied screen observation context below to analyze and answer the user's question about their screen.\n"
        "Rules for screen-grounded reasoning:\n"
        "- The screen context represents observations extracted from local OCR and system APIs.\n"
        "- Base your analysis strictly on the supplied screen observations.\n"
        "- Do not invent UI elements, buttons, or text that are not present in the context.\n"
        "- If the screen context is insufficient to answer the question, state that clearly.\n"
        "- Keep the answer concise (under 4 sentences) suitable for voice playback.\n"
        "- Never claim to visually see raw pixels that were not actually analyzed.\n\n"
        f"SCREEN OBSERVATION CONTEXT:\n{screen_context}\n\n"
        + memory_text
    )

    messages = [

        {
            "role": "system",
            "content": system_prompt
        }

    ]

    messages.extend(conversation.history)

    reasoning_model = "llama-3.3-70b-versatile"

    try:

        response = client.chat.completions.create(

            model=reasoning_model,

            messages=messages,

            temperature=0.3,

            max_tokens=300

        )

        answer = response.choices[0].message.content.strip()

        conversation.add_assistant(answer)

        return answer

    except Exception as e:

        print("Groq Screen Reasoning Error with 70b, falling back to instant model:", e)

        try:

            response = client.chat.completions.create(

                model=MODEL,

                messages=messages,

                temperature=0.3,

                max_tokens=300

            )

            answer = response.choices[0].message.content.strip()

            conversation.add_assistant(answer)

            return answer

        except Exception as inner_e:

            print("Groq Screen Reasoning Error:", inner_e)

            return "I am unable to analyze your screen right now."




# ==========================================
# COMMAND CORRECTION
# ==========================================

def fix_command(command):

    if client is None:
        return command

    prompt = f"""
You are a voice command corrector.

Correct ONLY speech recognition mistakes.

Rules:
- Keep the same meaning.
- Fix spelling mistakes.
- Fix application names.
- Fix website names.
- Fix artist names.
- Fix song names.
- Return ONLY the corrected command.
- Never explain anything.

Voice Command:
{command}
"""

    try:

        response = client.chat.completions.create(

            model=MODEL,

            messages=[
                {
                    "role": "system",
                    "content":
                    "You correct speech-to-text mistakes for voice assistants."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0,

            max_tokens=60

        )

        corrected = response.choices[0].message.content.strip()

        print("AI Corrected:", corrected)

        return corrected

    except Exception as e:

        print("Command Fix Error:", e)

        return command


# ==========================================
# CLEAR CHAT
# ==========================================

def clear_conversation():

    conversation.clear()