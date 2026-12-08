import os
import time
import json
import pandas as pd

from dotenv import load_dotenv
from google import genai

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# =========================================================
# 1. LOAD API KEY AND GEMINI
# =========================================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

client = genai.Client(api_key=API_KEY) if API_KEY else None


# =========================================================
# 2. LOAD KNOWLEDGE SOURCES
# =========================================================

events = pd.read_csv("events.csv")

events["date"] = pd.to_datetime(
    events["date"], errors="coerce"
).dt.strftime("%Y-%m-%d")

with open("campus_faq.txt", "r", encoding="utf-8") as file:
    faq_data = file.read()


# =========================================================
# 3. EVENT SEARCH TOOL
# =========================================================

def search_events(query=""):
    if not query.strip():
        return events.to_dict(orient="records")

    stop_words = {
        "what", "are", "the", "is", "a", "an",
        "available", "show", "me", "find", "some",
        "for", "in", "on", "please", "tell",
        "about", "any", "upcoming", "events",
        "event", "happening", "happen", "do"
    }

    words = [
        word.lower().strip("?,.!:")
        for word in query.split()
        if word.lower().strip("?,.!:") not in stop_words
    ]

    if not words:
        return events.to_dict(orient="records")

    matching_events = events[
        events.astype(str).apply(
            lambda row: any(
                word in " ".join(row).lower()
                for word in words
            ),
            axis=1
        )
    ]

    return matching_events.to_dict(orient="records")


# =========================================================
# 4. EVENT FILTER TOOL
# =========================================================

def filter_events(category=None, date=None):
    result = events.copy()

    if category:
        result = result[
            result["category"].str.lower() == category.lower()
        ]

    if date:
        result = result[result["date"] == date]

    return result.to_dict(orient="records")


# =========================================================
# 5. FAQ RETRIEVAL TOOL (RAG)
# =========================================================

faq_chunks = [
    chunk.strip()
    for chunk in faq_data.split("\n\n")
    if chunk.strip()
]

vectorizer = TfidfVectorizer(stop_words="english")
faq_vectors = vectorizer.fit_transform(faq_chunks)


def retrieve_faq(question):
    question_vector = vectorizer.transform([question])

    scores = cosine_similarity(
        question_vector,
        faq_vectors
    )[0]

    best_index = scores.argmax()

    if scores[best_index] < 0.08:
        return "No relevant FAQ information found."

    return faq_chunks[best_index]


# =========================================================
# 6. AUTOMATIC SOURCE SELECTION
# =========================================================

def select_source(question):
    question = question.lower()

    faq_keywords = [
        "register",
        "registration",
        "certificate",
        "eligibility",
        "fee",
        "fees",
        "cancel",
        "organizer",
        "guidelines",
        "participate",
        "multiple events",
        "how can i",
        "how do i",
        "rules"
    ]

    if any(word in question for word in faq_keywords):
        return "FAQ DOCUMENT"

    return "EVENT CSV"


# =========================================================
# 7. FORMAT RETRIEVED DATA FOR A READABLE FALLBACK
# =========================================================

def format_fallback_data(source_data, source_name):
    """
    Convert retrieved records into readable text when Gemini
    cannot respond. This avoids showing raw JSON in the chat.
    """

    if isinstance(source_data, list):
        if not source_data:
            return "I couldn't find matching information in the campus database."

        lines = []

        for index, item in enumerate(source_data, start=1):
            if not isinstance(item, dict):
                lines.append(f"{index}. {item}")
                continue

            event_name = item.get("event_name", "Campus event")
            category = item.get("category", "Not specified")
            date = item.get("date", "Not specified")
            event_time = item.get("time", "Not specified")
            venue = item.get("venue", "Not specified")
            description = item.get("description", "")

            lines.append(
                f"**{index}. {event_name}**\n"
                f"- Category: {category}\n"
                f"- Date: {date}\n"
                f"- Time: {event_time}\n"
                f"- Venue: {venue}"
            )

            if pd.notna(description) and str(description).strip():
                lines.append(f"- About: {description}")

            lines.append("")

        return "\n".join(lines).strip()

    if isinstance(source_data, dict):
        return "\n".join(
            f"- **{key.replace('_', ' ').title()}:** {value}"
            for key, value in source_data.items()
        )

    return str(source_data)


# =========================================================
# 8. GEMINI AI RESPONSE WITH RETRY
# =========================================================

def generate_answer(
    question,
    source_data,
    source_name,
    memory=""
):
    if not client:
        return (
            "The Gemini API key is missing. Please add GEMINI_API_KEY "
            "to your .env file and restart the Streamlit application."
        )

    prompt = f"""
You are CampusConnect AI, an intelligent campus event assistant.

Answer the student's question using ONLY the retrieved information.

SELECTED SOURCE:
{source_name}

RETRIEVED INFORMATION:
{source_data}

STUDENT PREFERENCES:
{memory}

INSTRUCTIONS:
1. Never invent event names, dates, venues or fees.
2. Only use information present in the retrieved source.
3. If information is missing, clearly mention it.
4. Give simple and student-friendly answers.
5. Recommend only events present in the database.
6. Use bullet points when listing events.
7. Do not invent registration links.
8. Never claim an event is officially confirmed beyond the dataset.

STUDENT QUESTION:
{question}
"""

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            return response.text or "I couldn't generate a response. Please try again."

        except Exception as error:
            error_message = str(error).upper()

            temporary_error = any(
                marker in error_message
                for marker in ["503", "UNAVAILABLE", "429", "RESOURCE_EXHAUSTED"]
            )

            if temporary_error and attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue

            readable_data = format_fallback_data(
                source_data,
                source_name
            )

            return (
                "⚠️ **Gemini is temporarily unavailable**, but I was able "
                "to retrieve information from the campus knowledge base.\n\n"
                f"### Retrieved information\n\n{readable_data}\n\n"
                "_You can try asking again in a moment for an AI-generated summary._"
            )

    return "Unable to generate an AI response right now. Please try again."


# =========================================================
# 9. MAIN CAMPUS AGENT
# =========================================================

def campus_agent(question, preferences=None):
    source = select_source(question)

    preferences = preferences or []
    memory = ", ".join(preferences)

    if source == "FAQ DOCUMENT":
        retrieved_data = retrieve_faq(question)

        if retrieved_data == "No relevant FAQ information found.":
            return {
                "source": source,
                "answer": retrieved_data,
                "retrieved_data": retrieved_data
            }

    else:
        retrieved_data = search_events(question)

        if not retrieved_data:
            return {
                "source": source,
                "answer": "No matching events were found in the event database.",
                "retrieved_data": []
            }

    answer = generate_answer(
        question,
        retrieved_data,
        source,
        memory
    )

    return {
        "source": source,
        "answer": answer,
        "retrieved_data": retrieved_data
    }


# =========================================================
# 10. PERSONALIZED RECOMMENDATION TOOL
# =========================================================

def recommend_events(preferences):
    if not preferences:
        return events.to_dict(orient="records")

    matching = events[
        events.apply(
            lambda row: any(
                preference.lower() in str(value).lower()
                for preference in preferences
                for value in row
            ),
            axis=1
        )
    ]

    return matching.to_dict(orient="records")


# =========================================================
# 11. GET ALL EVENTS
# =========================================================

def get_all_events():
    return events.to_dict(orient="records")


# =========================================================
# 12. GET AVAILABLE CATEGORIES
# =========================================================

def get_categories():
    return events["category"].dropna().unique().tolist()
