import streamlit as st
import rag
import time

st.set_page_config(page_title="ASTU Study Companion", page_icon="📚")

st.markdown("""
<style>
#MainMenu, footer {visibility: hidden;}
.block-container {max-width: 820px; padding-top: 2rem;}
h1, h2, h3, h4 {color: #D4AF37 !important;}
[data-testid="stSidebar"] {border-right: 1px solid #3a3320;}
[data-testid="stChatMessage"] {
    border-radius: 14px; padding: 0.9rem 1rem; margin-bottom: 0.5rem;
    background: #141414; border: 1px solid #2a2415;
}
.stButton button, .stDownloadButton button {
    border-radius: 10px; border: 1px solid #D4AF37;
    background: transparent; color: #D4AF37;
}
.stButton button:hover, .stDownloadButton button:hover {
    background: #D4AF37; color: #0A0A0A; border-color: #D4AF37;
}
[data-testid="stChatInput"] {border: 1px solid #D4AF37; border-radius: 12px;}
a {color: #D4AF37 !important;}
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_index():
    return rag.get_index()

index = load_index()

if "messages" not in st.session_state:
    st.session_state.messages = []
if "memory" not in st.session_state:
    st.session_state.memory = rag.new_memory()
if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0

def show_sources(sources):
    if sources:
        with st.expander("Sources"):
            for s in sources:
                st.caption(s["label"])
                st.write(s["text"])

def chat_as_text():
    lines = ["# ASTU Study Companion chat\n"]
    for m in st.session_state.messages:
        who = "You" if m["role"] == "user" else "AI"
        lines.append(f"**{who}:** {m['content']}\n")
        if m.get("sources"):
            lines.append("Sources: " + ", ".join(s["label"] for s in m["sources"]) + "\n")
    return "\n".join(lines)

# ---------- Sidebar ----------
with st.sidebar:
    st.title("📚 Study Companion")
    if st.button("➕ New chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.memory = rag.new_memory()
        st.rerun()

    st.download_button(
        "💾 Save chat",
        data=chat_as_text(),
        file_name="chat.md",
        mime="text/markdown",
        use_container_width=True,
        disabled=not st.session_state.messages,
    )

    with st.expander("⚙️ Settings"):
        model = st.selectbox("Model", rag.MODELS)
        temperature = st.slider("Temperature", 0.0, 1.0, 0.2, 0.1,
                                help="Low = precise and factual. High = more creative.")

    st.divider()
    st.subheader("Add documents")
    files = st.file_uploader(
        "PDF, TXT or MD",
        type=rag.SUPPORTED,
        accept_multiple_files=True,
        key=f"up{st.session_state.uploader_key}",
    )
    if files and st.button("Add to knowledge base", use_container_width=True):
        bar = st.progress(0.0)
        for f in files:
            try:
                rag.save_and_index(
                    index, f.name, f.getvalue(),
                    lambda d, t: bar.progress(d / t, text=f"Indexing {f.name}..."),
                )
            except Exception as e:
                st.error(f"{f.name}: {e}")
        st.session_state.uploader_key += 1
        st.rerun()

    st.divider()
    st.subheader("Your documents")
    for name in rag.list_files():
        c1, c2 = st.columns([4, 1])
        c1.caption(f"📄 {name}")
        if c2.button("🗑️", key=f"del_{name}", help=f"Delete {name}"):
            rag.delete_file(index, name)
            st.rerun()

# ---------- Main chat ----------
st.title("📚 Ask your documents")
st.caption("Upload your notes and PDFs, then chat with them. Answers come only from your files.")

if not rag.has_documents(index):
    st.info("Upload a document from the sidebar to get started.")
    st.stop()

if not st.session_state.messages:
    st.markdown("#### What would you like to know?")
    cols = st.columns(3)
    starters = ["Summarize my documents", "List the key points", "Quiz me on the material"]
    for col, text in zip(cols, starters):
        if col.button(text, use_container_width=True):
            st.session_state.pending = text
            st.rerun()

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        show_sources(m.get("sources"))

prompt = st.chat_input("Ask a question about your documents...") or st.session_state.pop("pending", None)
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        answer = None
        for attempt in range(3):
            try:
                # UPDATED: Added model and temperature
                engine = rag.get_chat_engine(index, st.session_state.memory, model, temperature)
                response = engine.stream_chat(prompt)
                answer = st.write_stream(response.response_gen)
                break
            except Exception as e:
                if "503" in str(e) or "429" in str(e):
                    st.warning("Model is busy, retrying...")
                    time.sleep(5 * (attempt + 1))
                else:
                    raise
        if answer is None:
            st.error("Google's model is overloaded right now. Please try again in a minute.")
            st.stop()

        sources, seen = [], set()
        for n in response.source_nodes:
            meta = n.node.metadata
            label = f"{meta.get('file_name')} (page {meta.get('page', '-')})"
            if label not in seen:
                seen.add(label)
                sources.append({"label": label, "text": n.node.get_content()[:300] + "..."})
        show_sources(sources)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "sources": sources}
    )