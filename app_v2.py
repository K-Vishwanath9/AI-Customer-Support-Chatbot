import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv
from datetime import datetime

# ==========================================
# CONFIG
# ==========================================

load_dotenv()

genai.configure(
    api_key=os.getenv("GOOGLE_API_KEY")
)

model = genai.GenerativeModel(
    "gemini-3.6-flash"
)

st.set_page_config(
    page_title="COGNI AI Enterprise",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_titles" not in st.session_state:
    st.session_state.chat_titles = []

if "questions_asked" not in st.session_state:
    st.session_state.questions_asked = 0

if "documents_loaded" not in st.session_state:
    st.session_state.documents_loaded = 0

if "images_analyzed" not in st.session_state:
    st.session_state.images_analyzed = 0

if "mode" not in st.session_state:
    st.session_state.mode = "AI Chat"

# ==========================================
# PREMIUM CSS
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

html, body, [class*="css"]{
font-family:'Inter',sans-serif;
}

.stApp{
background:
linear-gradient(
135deg,
#020617,
#0f172a,
#111827
);

background-size:400% 400%;

animation:
gradientMove 18s ease infinite;
}

@keyframes gradientMove{

0%{
background-position:0% 50%;
}

50%{
background-position:100% 50%;
}

100%{
background-position:0% 50%;
}

}

.hero-card{

background:
rgba(255,255,255,.05);

border:
1px solid rgba(255,255,255,.08);

backdrop-filter:
blur(20px);

padding:30px;

border-radius:28px;

margin-bottom:25px;
}

.main-title{

font-size:78px;

font-weight:900;

text-align:center;

background:
linear-gradient(
90deg,
#60a5fa,
#a855f7,
#06b6d4
);

-webkit-background-clip:text;

-webkit-text-fill-color:transparent;
}

.sub-title{

text-align:center;

font-size:20px;

color:#94a3b8;

margin-top:-10px;

margin-bottom:10px;
}

.glass-card{

background:
rgba(255,255,255,.05);

border:
1px solid rgba(255,255,255,.08);

backdrop-filter:
blur(20px);

padding:18px;

border-radius:20px;
}

.feature-card{

background:
rgba(255,255,255,.05);

border:
1px solid rgba(255,255,255,.08);

padding:20px;

border-radius:20px;

text-align:center;

transition:0.3s;
}

.feature-card:hover{

transform:
translateY(-5px);

border:
1px solid #60a5fa;
}

.footer{

text-align:center;

color:#94a3b8;

padding:20px;
}

.search-box{
margin-bottom:15px;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("🧠 COGNI AI")

    st.caption(
        "Enterprise Knowledge Platform"
    )

    st.markdown("---")

    st.subheader("⚙️ Workspace")

    mode = st.radio(
        "",
        [
            "AI Chat",
            "Document Analysis",
            "Image Analysis"
        ]
    )

    st.session_state.mode = mode

    st.markdown("---")

    search_history = st.text_input(
        "🔎 Search Chat History"
    )

    st.markdown("### 🕒 Recent Chats")

    if st.session_state.chat_titles:

        for item in reversed(
            st.session_state.chat_titles[-12:]
        ):

            if (
                search_history.lower()
                in
                item.lower()
            ):
                st.caption(
                    "• " + item
                )

    else:

        st.caption(
            "No conversations yet"
        )

    st.markdown("---")

    st.subheader("📊 Analytics")

    st.metric(
        "Questions",
        st.session_state.questions_asked
    )

    st.metric(
        "Documents",
        st.session_state.documents_loaded
    )

    st.metric(
        "Images",
        st.session_state.images_analyzed
    )

    st.markdown("---")

    if st.button(
        "🗑 Clear Chat"
    ):
        st.session_state.messages = []
        st.session_state.chat_titles = []
        st.rerun()

# ==========================================
# HERO
# ==========================================

st.markdown("""
<div class="hero-card">

<div class="main-title">
🧠 COGNI AI
</div>

<div class="sub-title">
Enterprise Knowledge, Document & Vision Assistant
</div>

</div>
""", unsafe_allow_html=True)

# ==========================================
# DASHBOARD
# ==========================================

a,b,c,d = st.columns(4)

with a:
    st.metric(
        "Model",
        "Gemini"
    )

with b:
    st.metric(
        "Status",
        "Online"
    )

with c:
    st.metric(
        "Workspace",
        st.session_state.mode
    )

with d:
    st.metric(
        "Version",
        "3.6"
    )

# ==========================================
# FEATURES
# ==========================================

st.markdown("## 🚀 Platform Features")

c1,c2,c3,c4 = st.columns(4)

with c1:
    st.info(
        "🤖 AI Conversations"
    )

with c2:
    st.info(
        "📄 Document Intelligence"
    )

with c3:
    st.info(
        "🖼 Vision Analysis"
    )

with c4:
    st.info(
        "📊 Analytics Dashboard"
    )
    # ==========================================
# KNOWLEDGE CENTER
# ==========================================

from PIL import Image
from pypdf import PdfReader
from docx import Document

document_text = ""

st.markdown("---")
st.markdown("## 📂 Knowledge Center")

if st.session_state.mode == "Document Analysis":

    st.markdown("""
    <div class="glass-card">
    <h3>📄 Document Intelligence</h3>
    Upload PDF, DOCX or TXT files and ask questions about them.
    </div>
    """, unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Drop your document here",
        type=["pdf","docx","txt"]
    )

    if uploaded_file:

        try:

            # TXT
            if uploaded_file.name.endswith(".txt"):

                document_text = (
                    uploaded_file.read()
                    .decode("utf-8")
                )

            # PDF
            elif uploaded_file.name.endswith(".pdf"):

                pdf_reader = PdfReader(
                    uploaded_file
                )

                for page in pdf_reader.pages:

                    txt = page.extract_text()

                    if txt:
                        document_text += txt + "\n"

            # DOCX
            elif uploaded_file.name.endswith(".docx"):

                doc = Document(
                    uploaded_file
                )

                for para in doc.paragraphs:

                    document_text += (
                        para.text + "\n"
                    )

            st.session_state.documents_loaded += 1

            st.success(
                f"✅ Loaded: {uploaded_file.name}"
            )

            with st.expander(
                "📖 Preview Document"
            ):

                st.write(
                    document_text[:5000]
                )

            st.info(
                f"Characters Loaded: {len(document_text)}"
            )

        except Exception as e:

            st.error(
                f"Document Error: {e}"
            )

# ==========================================
# IMAGE CENTER
# ==========================================

elif st.session_state.mode == "Image Analysis":

    st.markdown("""
    <div class="glass-card">
    <h3>🖼 Vision Intelligence</h3>
    Upload images and let Gemini analyze them.
    </div>
    """, unsafe_allow_html=True)

    uploaded_image = st.file_uploader(
        "Upload Image",
        type=[
            "jpg",
            "jpeg",
            "png",
            "webp"
        ]
    )

    if uploaded_image:

        image = Image.open(
            uploaded_image
        )

        st.image(
            image,
            use_container_width=True
        )

        col1,col2,col3 = st.columns(3)

        with col1:
            st.metric(
                "Width",
                image.size[0]
            )

        with col2:
            st.metric(
                "Height",
                image.size[1]
            )

        with col3:
            st.metric(
                "Format",
                image.format
            )

        if st.button(
            "🔍 Analyze Image"
        ):

            with st.spinner(
                "Analyzing..."
            ):

                try:

                    response = (
                        model.generate_content(
                            [
                                """
Analyze this image professionally.

Explain:

1. Scene overview
2. Objects detected
3. People (if present)
4. Environment
5. Important observations
6. Visible text
7. Summary
                                """,
                                image
                            ]
                        )
                    )

                    st.session_state.images_analyzed += 1

                    st.markdown(
                        f"""
<div class="glass-card">
<h3>🧠 Analysis Result</h3>
{response.text}
</div>
                        """,
                        unsafe_allow_html=True
                    )

                except Exception as e:

                    st.error(
                        f"Image Error: {e}"
                    )

# ==========================================
# AI CHAT SECTION
# ==========================================

st.markdown("---")
st.markdown("## 💬 Conversation")

if len(st.session_state.messages) == 0:

    st.info(
        """
Welcome to COGNI AI Enterprise.

Capabilities:

• AI Assistant
• PDF Analysis
• DOCX Analysis
• TXT Analysis
• Image Understanding
• Session Analytics
• Chat Export
• Knowledge Assistant
        """
    )

# ==========================================
# CHAT EXPORT
# ==========================================

if st.session_state.messages:

    chat_export = ""

    for msg in st.session_state.messages:

        chat_export += (
            f"{msg['role']} : "
            f"{msg['content']}\n\n"
        )

    st.download_button(
        "💾 Download Conversation",
        chat_export,
        file_name="cogni_chat.txt",
        mime="text/plain"
    )

# ==========================================
# CHAT DISPLAY
# ==========================================

for msg in st.session_state.messages:

    if msg["role"] == "user":

        st.markdown(
            f"""
<div style="
background:linear-gradient(
90deg,
#2563eb,
#3b82f6
);
padding:18px;
border-radius:18px;
margin-bottom:12px;
color:white;
">

👤 {msg['content']}

</div>
            """,
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            f"""
<div style="
background:rgba(255,255,255,.05);
padding:18px;
border-radius:18px;
margin-bottom:12px;
border:1px solid rgba(255,255,255,.08);
color:white;
">

🧠 {msg['content']}

</div>
            """,
            unsafe_allow_html=True
        )
        # ==========================================
# AI ENGINE
# ==========================================

question = st.chat_input(
    "💬 Ask COGNI AI anything..."
)

if question:

    st.session_state.questions_asked += 1

    if question not in st.session_state.chat_titles:
        st.session_state.chat_titles.append(
            question[:60]
        )

    st.session_state.messages.append(
        {
            "role":"user",
            "content":question,
            "time":datetime.now().strftime("%H:%M")
        }
    )

    try:

        with st.spinner(
            "🧠 COGNI AI is thinking..."
        ):

            # DOCUMENT MODE

            if (
                st.session_state.mode
                ==
                "Document Analysis"
                and
                document_text
            ):

                prompt = f"""
You are COGNI AI Enterprise.

Answer ONLY from the document.

Document:

{document_text[:20000]}

Question:

{question}

Rules:

- Use document first
- Be professional
- Use bullet points when useful
- If answer not found say:
'Information not found in uploaded document.'
"""

                response = model.generate_content(
                    prompt
                )

            # NORMAL CHAT

            else:

                prompt = f"""
You are COGNI AI Enterprise.

You are a premium enterprise AI assistant.

Provide:

• Professional answers
• Clear formatting
• Examples when useful
• Bullet points when useful
• Modern explanations

Question:

{question}
"""

                response = model.generate_content(
                    prompt
                )

            answer = response.text

    except Exception as e:

        answer = (
            f"Error: {str(e)}"
        )

    st.session_state.messages.append(
        {
            "role":"assistant",
            "content":answer,
            "time":datetime.now().strftime("%H:%M")
        }
    )

    st.rerun()

# ==========================================
# QUICK ACTIONS
# ==========================================

st.markdown("---")
st.markdown("## ⚡ Quick Actions")

q1,q2,q3,q4 = st.columns(4)

with q1:

    if st.button(
        "🤖 Explain AI"
    ):
        st.session_state.messages.append(
            {
                "role":"user",
                "content":"Explain Artificial Intelligence"
            }
        )
        st.rerun()

with q2:

    if st.button(
        "🐍 Python Example"
    ):
        st.session_state.messages.append(
            {
                "role":"user",
                "content":"Write a Python example"
            }
        )
        st.rerun()

with q3:

    if st.button(
        "💡 Startup Idea"
    ):
        st.session_state.messages.append(
            {
                "role":"user",
                "content":"Suggest an innovative startup idea"
            }
        )
        st.rerun()

with q4:

    if st.button(
        "📚 Machine Learning"
    ):
        st.session_state.messages.append(
            {
                "role":"user",
                "content":"Explain Machine Learning"
            }
        )
        st.rerun()

# ==========================================
# SESSION DASHBOARD
# ==========================================

st.markdown("---")
st.markdown("## 📈 Session Dashboard")

d1,d2,d3,d4 = st.columns(4)

with d1:
    st.metric(
        "Questions Asked",
        st.session_state.questions_asked
    )

with d2:
    st.metric(
        "Documents Loaded",
        st.session_state.documents_loaded
    )

with d3:
    st.metric(
        "Images Analyzed",
        st.session_state.images_analyzed
    )

with d4:
    st.metric(
        "Messages",
        len(st.session_state.messages)
    )

# ==========================================
# PREMIUM FEATURE CARDS
# ==========================================

st.markdown("---")
st.markdown("## 🚀 Enterprise Capabilities")

f1,f2,f3,f4 = st.columns(4)

with f1:
    st.markdown("""
<div class='feature-card'>
<h3>🧠 AI Assistant</h3>
Advanced conversational intelligence
</div>
""", unsafe_allow_html=True)

with f2:
    st.markdown("""
<div class='feature-card'>
<h3>📄 Documents</h3>
PDF, DOCX and TXT understanding
</div>
""", unsafe_allow_html=True)

with f3:
    st.markdown("""
<div class='feature-card'>
<h3>🖼 Vision</h3>
Image analysis and interpretation
</div>
""", unsafe_allow_html=True)

with f4:
    st.markdown("""
<div class='feature-card'>
<h3>📊 Analytics</h3>
Live session intelligence
</div>
""", unsafe_allow_html=True)

# ==========================================
# SYSTEM STATUS
# ==========================================

st.markdown("---")
st.markdown("## 🟢 System Status")

s1,s2,s3 = st.columns(3)

with s1:
    st.success("Gemini Connected")

with s2:
    st.success("AI Engine Online")

with s3:
    st.success("Enterprise Mode Active")

# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown(
"""
<div class='footer'>

<h3>🧠 COGNI AI ENTERPRISE</h3>

Enterprise Knowledge, Document & Vision Platform

Built for Intelligent Conversations, Document Intelligence and Visual Understanding

Version 1.0 Enterprise Edition

</div>
""",
unsafe_allow_html=True
)