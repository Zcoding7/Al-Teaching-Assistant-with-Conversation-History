import io
import html
import streamlit as st
from hf import generate_response

CSS = """
<style>
.history-wrap {
    max-height: 420px;
    overflow-y: auto;
    padding-right: 6px;
}
.qa-card {
    border: 1px solid #e6e6e6;
    background: white;
    border-radius: 10px;
    padding: 14px 16px;
    margin: 10px 0;
}
.q {
    font-weight: 700;
    color: #0a6ebd;
    margin-bottom: 8px;
}
.a {
    white-space: pre-wrap;
    color: #333;
    line-height: 1.5;
}
</style>
"""

def export_bytes(history):
    text = ""
    for i, h in enumerate(history, 1):
        text += f"Q{i}: {h['question']}\n"
        text += f"A{i}: {h['answer']}\n\n"
    return io.BytesIO(text.encode("utf-8"))

def setup_ui():
    st.set_page_config(
        page_title="AI Teaching Assistant",
        page_icon="🤖",
        layout="centered"
    )

    st.sidebar.header("⚙️ Settings")
    default_key = ""
    try:
        default_key = st.secrets.get("HF_API_KEY", "")
    except Exception:
        default_key = ""

    user_api_key = st.sidebar.text_input(
        "Hugging Face API Token",
        value=default_key,
        type="password"
    )
    temperature = st.sidebar.slider("Temperature", 0.0, 1.0, 0.3, 0.1)
    max_tokens = st.sidebar.slider("Max Tokens", 128, 2048, 512, 64)

    st.title("🤖 AI Teaching Assistant")
    st.write(
        "Ask me anything about various subjects, "
        "and I'll provide an insightful answer."
    )

    st.session_state.setdefault("history", [])

    col1, col2 = st.columns([1, 2])
    with col1:
        if st.button("🧹 Clear Conversation"):
            st.session_state.history = []
            st.rerun()

    with col2:
        if st.session_state.history:
            st.download_button(
                label="📤 Export Chat History",
                data=export_bytes(st.session_state.history),
                file_name="AI_Teaching_Assistant.txt",
                mime="text/plain"
            )

    st.divider()

    with st.form("question_form"):
        user_input = st.text_area(
            "Enter your question:",
            placeholder="Ask your question here..."
        )
        submitted = st.form_submit_button(
            "🚀 Ask AI",
            use_container_width=True
        )

    if submitted:
        q = user_input.strip()
        if q:
            with st.spinner("Generating AI response..."):
                answer = generate_response(
                    q,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    custom_key=user_api_key
                )
            st.session_state.history.insert(
                0,
                {
                    "question": q,
                    "answer": answer
                }
            )
            st.rerun()
        else:
            st.warning("Please enter a question.")

    st.markdown("### 📚 Conversation History")
    st.markdown(CSS, unsafe_allow_html=True)

    cards = []
    for i, h in enumerate(st.session_state.history, 1):
        question = html.escape(h["question"])
        answer = html.escape(h["answer"])
        cards.append(
            f"""
            <div class="qa-card">
                <div class="q">Q{i}: {question}</div>
                <div class="a">{answer}</div>
            </div>
            """
        )

    st.markdown(
        '<div class="history-wrap">'
        + "".join(cards)
        + '</div>',
        unsafe_allow_html=True
    )

def main():
    setup_ui()

if __name__ == "__main__":
    main()
