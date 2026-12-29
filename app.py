import streamlit as st

from src.generator import generate_answer


# =========================================
# 1. Page configuration
# =========================================

st.set_page_config(
    page_title="Medical Knowledge Assistant",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================
# 2. Custom CSS
# =========================================

st.markdown("""
<style>
.stApp { background-color: #0e1117; }
.main-title { font-size: 32px; font-weight: bold; color: #4ade80; }
.subtitle { color: #9ca3af; font-size: 15px; }
[data-testid="stChatMessage"] {
    border-radius: 12px; padding: 12px; margin-bottom: 12px;
}
.source-card {
    border-left: 3px solid #4ade80;
    padding: 6px 10px;
    margin: 6px 0;
    background: rgba(74, 222, 128, 0.05);
    border-radius: 4px;
}
.source-meta { color: #9ca3af; font-size: 12px; }
.source-snippet { color: #d1d5db; font-size: 13px; }
</style>
""", unsafe_allow_html=True)


# =========================================
# 3. Session state
# =========================================

if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# =========================================
# 4. Sidebar
# =========================================

with st.sidebar:
    st.title("🏥 Medical AI")
    st.markdown("---")
    st.subheader("About")
    st.write("Your AI-powered medical knowledge assistant using RAG and LLMs.")
    st.markdown("---")
    st.subheader("Knowledge Base")
    st.success("Medical PDF connected")
    st.markdown("---")

    if st.button("🗑️ Clear Conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending_question = None
        st.rerun()

    st.markdown("---")
    st.warning("Educational information only. Not a replacement for professional medical advice.")


# =========================================
# 5. Main heading
# =========================================

st.markdown('<div class="main-title">Medical Knowledge Assistant</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Ask questions from your medical PDF using Retrieval Augmented Generation.</div>',
    unsafe_allow_html=True,
)
st.markdown("---")


# =========================================
# 6. Welcome screen (hidden while a suggestion is pending)
# =========================================

# Show welcome only when there is no history AND no suggestion was just clicked.
# This prevents the welcome screen from re-rendering on the same rerun that
# handles a suggestion click.
if not st.session_state.messages and not st.session_state.pending_question:
    st.info("Welcome! Ask a question about the medical information in your document.")
    st.markdown("### Suggested Questions")

    suggestions = [
        "What is diabetes?",
        "What are the symptoms of diabetes?",
        "Explain the causes of hypertension.",
        "What are the treatment options?",
    ]

    columns = st.columns(2)
    for i, suggestion in enumerate(suggestions):
        with columns[i % 2]:
            if st.button(suggestion, key=f"suggestion_{i}", use_container_width=True):
                st.session_state.pending_question = suggestion
                st.rerun()


# =========================================
# 7. Display conversation history
# =========================================

def render_sources(sources):
    """Render an expander listing each source's page + score + snippet."""
    if not sources:
        st.caption("No document sources were returned.")
        return

    with st.expander(f"📚 View PDF Sources ({len(sources)})"):
        for source in sources:
            page = source.get("page", "unknown")
            score = source.get("rerank_score")
            snippet = source.get("snippet", "")

            score_str = f"{score:.3f}" if isinstance(score, (int, float)) else "n/a"

            st.markdown(
                f'<div class="source-card">'
                f'<div class="source-meta">Page {page} · rerank score {score_str}</div>'
                f'<div class="source-snippet">{snippet}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant":
            render_sources(message.get("sources", []))


# =========================================
# 8. User input
# =========================================

# Prefer chat_input if the user typed something; otherwise use a pending suggestion.
typed = st.chat_input("Ask your medical question...")
if typed:
    question = typed
    st.session_state.pending_question = None  # typed text overrides any pending suggestion
else:
    question = st.session_state.pending_question
    st.session_state.pending_question = None  # consume


# =========================================
# 9. Generate response
# =========================================

if question:
    # Snapshot history BEFORE appending the current question.
    chat_history = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages
    ]

    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching medical knowledge..."):
            try:
                result = generate_answer(question, chat_history=chat_history)
                answer = result.get("answer", "").strip()
                sources = result.get("sources", [])

                if answer:
                    st.markdown(answer)
                else:
                    st.warning("The assistant returned an empty response.")

                render_sources(sources)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer or "(empty response)",
                    "sources": sources,
                })

            except Exception as error:  # noqa: BLE001
                fallback = (
                    "Something went wrong while generating the response. "
                    "Please try again or rephrase your question."
                )
                st.error(fallback)
                with st.expander("Debug details"):
                    st.exception(error)

                # Keep history paired so the next question isn't orphaned.
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": fallback,
                    "sources": [],
                })


# =========================================
# 10. Footer
# =========================================

st.markdown("---")
st.caption("Medical Knowledge Assistant | Built with Python, ChromaDB, Sentence Transformers and Groq")