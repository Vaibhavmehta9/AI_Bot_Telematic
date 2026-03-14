import streamlit as st
from utils import CompanyBot

# =====================================================
# PAGE CONFIG
# =====================================================
st.set_page_config(
    page_title="Telematic AI",
    page_icon="📡",
    layout="wide"
)

# =====================================================
# LOAD BOT
# =====================================================
@st.cache_resource
def load_bot():
    return CompanyBot()

bot = load_bot()

# =====================================================
# CSS
# =====================================================
st.markdown("""
<style>

.stApp{
background:#f8fafc;
font-family:Inter;
}

/* Header */

.header{
text-align:center;
padding-top:40px;
}

.title{
font-size:42px;
font-weight:700;
color:#0f172a;
}

.subtitle{
color:#64748b;
}

/* Chat bubbles */

[data-testid="stChatMessage"]{
background:white;
border-radius:14px;
padding:18px;
border:1px solid #e2e8f0;
margin-bottom:10px;
}

/* Hide drag text */

[data-testid="stFileUploaderDropzoneInstructions"]{
display:none;
}

/* Hide limit text */

[data-testid="stFileUploaderFileLimit"]{
display:none;
}

/* Remove uploader border */

[data-testid="stFileUploader"] section{
border:none;
background:transparent;
padding:0;
}

/* Fixed bottom bar */

.fixed-bottom{
position:fixed;
bottom:0;
left:18rem;
right:1rem;
background:white;
padding:12px;
border-top:1px solid #e2e8f0;
z-index:100;
}

/* Thinking animation */

@keyframes pulse{
0%{opacity:0.4;}
50%{opacity:1;}
100%{opacity:0.4;}
}

.thinking{
color:#2563eb;
font-weight:600;
animation:pulse 1.5s infinite;
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# SESSION STATE
# =====================================================
if "messages" not in st.session_state:
    st.session_state.messages=[]

if "files" not in st.session_state:
    st.session_state.files=[]

if "module" not in st.session_state:
    st.session_state.module="Troubleshooting"

if "language" not in st.session_state:
    st.session_state.language="english"

# =====================================================
# SIDEBAR
# =====================================================
with st.sidebar:

    st.title("⚙️ Control Panel")

    st.session_state.module = st.selectbox(
        "AI Module",
        ["Troubleshooting","Alarm Analysis","Optimization","Prechecks"]
    )

    lang = st.selectbox(
        "🌐 Language",
        ["English","Mexican Spanish"]
    )

    st.session_state.language = "english" if lang=="English" else "mexican"

    st.divider()

    if st.button("🧹 New Chat"):
        st.session_state.messages=[]
        st.session_state.files=[]
        st.rerun()

# =====================================================
# HEADER
# =====================================================
if len(st.session_state.messages)==0:

    st.markdown("""
    <div class="header">
    <div class="title">📡 Telematic AI Core</div>
    <div class="subtitle">
    Upload network logs or diagrams to start analysis
    </div>
    </div>
    """, unsafe_allow_html=True)

else:
    st.markdown("### 📡 Telematic AI")

# =====================================================
# CHAT HISTORY
# =====================================================
chat_container = st.container()

with chat_container:

    for msg in st.session_state.messages:

        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

# =====================================================
# FIXED INPUT BAR
# =====================================================
st.markdown('<div class="fixed-bottom">', unsafe_allow_html=True)

col1, col2 = st.columns([1.2,10])

with col1:
    st.markdown("<div style='margin-top:8px'></div>", unsafe_allow_html=True)
    
    uploaded = st.file_uploader(
        "",
        accept_multiple_files=True,
        label_visibility="collapsed"
    )

with col2:
    query = st.chat_input("Ask about network issues...")

st.markdown('</div>', unsafe_allow_html=True)

# =====================================================
# PROCESS QUERY
# =====================================================
if query:

    st.session_state.messages.append({
        "role":"user",
        "content":query
    })

    with st.chat_message("assistant"):

        thinking = st.empty()

        thinking.markdown(
            "<p class='thinking'>🧠 Analyzing operational data...</p>",
            unsafe_allow_html=True
        )

        combined_query=query
        context=""

        for f in st.session_state.files:

            try:

                if f.type.startswith("image"):
                    context += bot.process_image(f)

                elif f.name.endswith(".pdf"):
                    context += bot.process_pdf(f)

                elif f.name.endswith(".xlsx"):
                    docs = bot.process_excel(f)
                    context += " ".join(d.page_content for d in docs)

            except:
                pass

        if context:
            combined_query += f"\n\nFILE CONTEXT:\n{context}"

        response = bot.get_answer(
            combined_query,
            st.session_state.module,
            st.session_state.language
        )

        thinking.empty()

        st.markdown(response["answer"])

        st.session_state.messages.append({
            "role":"assistant",
            "content":response["answer"]
        })

        st.rerun()