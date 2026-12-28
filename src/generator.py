
import os

from dotenv import load_dotenv
from groq import Groq

from src.retriever import retrieve_documents


# ==========================================
# ENVIRONMENT CONFIGURATION
# ==========================================

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
)

DEFAULT_TOP_K = 5
DEFAULT_MIN_SIMILARITY = 0.30


# ==========================================
# INITIALIZE GROQ
# ==========================================

if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY is missing from your .env file."
    )

client = Groq(
    api_key=GROQ_API_KEY
)


# ==========================================
# FORMAT CHAT HISTORY
# ==========================================

def format_chat_history(chat_history):

    if not chat_history:
        return "No previous conversation."

    formatted_history = []

    for message in chat_history[-6:]:

        if not isinstance(message, dict):
            continue

        role = message.get("role", "user")

        content = message.get(
            "content",
            message.get("text", "")
        )

        if role not in ["user", "assistant"]:
            continue

        if not isinstance(content, str):
            continue

        formatted_history.append(
            f"{role.capitalize()}: {content}"
        )

    return "\n".join(formatted_history)


# ==========================================
# QUESTION REWRITING
# ==========================================

def rewrite_question(question, chat_history=None):

    if not chat_history:
        return question

    history = format_chat_history(chat_history)

    prompt = f"""
You are a question rewriting assistant.

Rewrite the latest user question into a standalone
question using the conversation history.

Rules:
- Preserve the original meaning.
- Resolve references such as it, they, this, and that.
- Do not answer the question.
- Do not add medical information.
- Return only the rewritten question.

Conversation history:
{history}

Latest question:
{question}

Standalone question:
"""

    try:

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0,
            max_completion_tokens=200
        )

        rewritten = response.choices[0].message.content

        if rewritten and rewritten.strip():
            return rewritten.strip()

        return question

    except Exception as error:

        print("Question rewriting error:", error)

        return question


# ==========================================
# BUILD MEDICAL CONTEXT
# ==========================================

def build_context(documents):

    if not documents:
        return (
            "No relevant information was found "
            "in the uploaded medical document."
        )

    context_parts = []

    for index, item in enumerate(documents, 1):

        metadata = item.get("metadata", {})

        page = metadata.get(
            "page",
            metadata.get("page_number", "Unknown")
        )

        content = item.get("document", "")

        context_parts.append(
            f"""
SOURCE {index}
Page: {page}
Similarity: {item.get("similarity", 0):.4f}

Content:
{content}
"""
        )

    return "\n".join(context_parts)


# ==========================================
# FORMAT SOURCES
# ==========================================

def format_sources(documents):

    sources = []

    for index, item in enumerate(documents, 1):

        metadata = item.get("metadata", {})

        sources.append({
            "source": index,
            "content": item.get("document", ""),
            "metadata": metadata,
            "page": metadata.get(
                "page",
                metadata.get("page_number", "Unknown")
            ),
            "similarity": round(
                float(item.get("similarity", 0)),
                4
            )
        })

    return sources


# ==========================================
# GENERATE MEDICAL ANSWER
# ==========================================

def generate_answer(
    question,
    chat_history=None,
    top_k=DEFAULT_TOP_K,
    min_similarity=DEFAULT_MIN_SIMILARITY
):

    # Always return the same dictionary structure
    result = {
        "answer": "",
        "sources": []
    }

    if not isinstance(question, str) or not question.strip():

        result["answer"] = "Please enter a valid question."

        return result

    try:

        # STEP 1: Rewrite question
        search_question = rewrite_question(
            question,
            chat_history
        )

        print("\nSearch question:", search_question)

        # STEP 2: Retrieve documents
        documents = retrieve_documents(
            search_question,
            top_k=top_k,
            min_similarity=min_similarity
        )

        print("Retrieved documents:", len(documents))

        # STEP 3: Build context
        context = build_context(documents)

        # STEP 4: Format chat history
        history = format_chat_history(
            chat_history
        )

        # STEP 5: System prompt
        system_prompt = """
You are a Medical Knowledge Assistant powered by
Retrieval-Augmented Generation (RAG).

Your primary purpose is to answer questions using
the provided medical document context.

STRICT RULES:

1. Use the retrieved medical context as your
   primary source.

2. Never invent medical facts or references.

3. If the information is not present in the
   retrieved context, clearly say that.

4. Explain medical concepts in simple language.

5. Mention source page numbers whenever available.

6. Never diagnose a patient.

7. Never prescribe medicines or recommend
   changing treatment.

8. For serious or emergency symptoms, advise
   seeking appropriate medical care.

9. Distinguish document-supported information
   from general explanatory information.

10. Be accurate and concise.
"""

        # STEP 6: User prompt
        user_prompt = f"""
Previous conversation:
{history}

Current user question:
{question}

Retrieved medical document context:
{context}

Answer the current question using the context.

Mention relevant source page numbers.

If the retrieved context is insufficient,
state that clearly instead of guessing.

Medical answer:
"""

        # STEP 7: Groq API
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            temperature=0.2,
            max_completion_tokens=1500
        )

        answer = response.choices[0].message.content

        if not answer:
            answer = "The model returned an empty response."

        # STEP 8: Return answer and sources
        result["answer"] = answer.strip()

        result["sources"] = format_sources(
            documents
        )

        return result

    except Exception as error:

        print("Answer generation error:", error)

        result["answer"] = (
            f"Sorry, an error occurred: {str(error)}"
        )

        result["sources"] = []

        return result


# ==========================================
# TEST GENERATOR
# ==========================================

if __name__ == "__main__":

    question = "What is diabetes?"

    result = generate_answer(
        question,
        chat_history=None,
        top_k=5,
        min_similarity=0.30
    )

    print("\nANSWER:")
    print(result["answer"])

    print("\nSOURCES:")

    for source in result["sources"]:

        print("\nSource:", source["source"])
        print("Page:", source["page"])
        print("Similarity:", source["similarity"])
        print("Content:", source["content"][:300])
