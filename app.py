import streamlit as st
from chatbot import get_response

st.set_page_config(
    page_title="LangChain Chatbot",
    page_icon="🤖",
    layout="centered"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .main {
        max-width: 800px;
        margin: 0 auto;
    }

    .stChatMessage {
        border-radius: 12px;
        padding: 4px 0;
    }

    .meta-box {
        background: #f7f8fa;
        border: 1px solid #e2e5ea;
        border-radius: 10px;
        padding: 14px 18px;
        margin-top: 10px;
        font-size: 0.875rem;
        color: #374151;
    }

    .badge {
        display: inline-block;
        background: #1e40af;
        color: white;
        border-radius: 6px;
        padding: 2px 10px;
        font-size: 0.78rem;
        font-weight: 500;
        margin-right: 6px;
        margin-bottom: 4px;
    }

    .confidence-bar-outer {
        background: #e5e7eb;
        border-radius: 6px;
        height: 8px;
        width: 100%;
        margin-top: 4px;
    }

    .confidence-bar-inner {
        background: #1e40af;
        border-radius: 6px;
        height: 8px;
    }

    h1 {
        font-size: 1.6rem;
        font-weight: 600;
        color: #111827;
    }

    .subtext {
        color: #6b7280;
        font-size: 0.9rem;
        margin-top: -8px;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

st.title("🤖 LangChain Chatbot")
st.markdown('<p class="subtext">Powered by RunnableBranch · RunnableParallel · Pydantic</p>', unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### About")
    st.markdown(
        "This chatbot uses **LangChain LCEL** to route your question "
        "to the right specialist and generate structured responses."
    )
    st.markdown("**Routing Logic:**")
    st.markdown("- 💻 Programming questions → Code Assistant")
    st.markdown("- 🔢 Math questions → Math Tutor")
    st.markdown("- 💬 Everything else → General Assistant")
    st.divider()
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and "data" in msg:
            data = msg["data"]
            with st.expander("📊 Structured Response Details"):
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"**Category:** `{data['category']}`")
                    st.markdown(f"**Confidence:** {int(data['confidence'] * 100)}%")
                    bar_width = int(data['confidence'] * 100)
                    st.markdown(
                        f'<div class="confidence-bar-outer">'
                        f'<div class="confidence-bar-inner" style="width:{bar_width}%"></div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                with col2:
                    st.markdown("**Summary:**")
                    st.markdown(f"*{data['summary']}*")

                st.markdown("**Keywords:**")
                kw_html = " ".join([f'<span class="badge">{kw}</span>' for kw in data["keywords"]])
                st.markdown(f'<div class="meta-box">{kw_html}</div>', unsafe_allow_html=True)

                st.markdown("**Follow-up Questions:**")
                for q in data["followup_questions"]:
                    st.markdown(f"• {q}")

user_input = st.chat_input("Ask me anything about programming, math, or general topics...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                data = get_response(user_input)
                response_text = data["answer"]

                st.markdown(response_text)

                with st.expander("📊 Structured Response Details"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown(f"**Category:** `{data['category']}`")
                        st.markdown(f"**Confidence:** {int(data['confidence'] * 100)}%")
                        bar_width = int(data['confidence'] * 100)
                        st.markdown(
                            f'<div class="confidence-bar-outer">'
                            f'<div class="confidence-bar-inner" style="width:{bar_width}%"></div>'
                            f'</div>',
                            unsafe_allow_html=True
                        )
                    with col2:
                        st.markdown("**Summary:**")
                        st.markdown(f"*{data['summary']}*")

                    st.markdown("**Keywords:**")
                    kw_html = " ".join([f'<span class="badge">{kw}</span>' for kw in data["keywords"]])
                    st.markdown(f'<div class="meta-box">{kw_html}</div>', unsafe_allow_html=True)

                    st.markdown("**Follow-up Questions:**")
                    for q in data["followup_questions"]:
                        st.markdown(f"• {q}")

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response_text,
                    "data": data
                })

            except Exception as e:
                error_msg = f"Something went wrong: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})
