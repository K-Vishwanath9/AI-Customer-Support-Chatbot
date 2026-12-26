import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv
from PIL import Image
from pypdf import PdfReader
from docx import Document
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
    page_title="COGNI AI",
    page_icon="🧠",
    layout="wide"
)

# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "questions_asked" not in st.session_state:
    st.session_state.questions_asked = 0

if "documents_loaded" not in st.session_state:
    st.session_state.documents_loaded = 0

if "images_analyzed" not in st.session_state:
    st.session_state.images_analyzed = 0

if "mode" not in st.session_state:
    st.session_state.mode = "Chat"

document_text = ""

# ==========================================
# STYLING
# ==========================================

st.markdown("""
<style>

.stApp{
background:
linear-gradient(
135deg,
#020617,
#0f172a,
#111827
);
color:white;
}

.main-title{
font-size:90px;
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

margin-top:10px;
margin-bottom:5px;
}

.sub-title{
text-align:center;
font-size:22px;
color:#94a3b8;
margin-bottom:25px;
}

.hero-card{
background:
rgba(255,255,255,.05);

padding:25px;

border-radius:25px;

backdrop-filter:blur(15px);

border:
1px solid rgba(255,255,255,.08);

margin-bottom:20px;
}

.user-msg{

background:
linear-gradient(
90deg,
#2563eb,
#3b82f6
);

padding:16px;
border-radius:18px;
margin:10px 0;

color:white;

box-shadow:
0px 0px 15px rgba(59,130,246,.4);

}

.bot-msg{

background:
rgba(255,255,255,.05);

padding:16px;

border-radius:18px;

margin:10px 0;

backdrop-filter:blur(15px);

border:
1px solid rgba(255,255,255,.08);

color:white;

}

[data-testid="stMetric"]{

background:
rgba(255,255,255,.05);

padding:20px;

border-radius:18px;

backdrop-filter:blur(12px);

border:
1px solid rgba(255,255,255,.08);

}

.feature-card{

background:
rgba(255,255,255,.05);

padding:20px;

border-radius:18px;

text-align:center;

backdrop-filter:blur(12px);

border:
1px solid rgba(255,255,255,.08);

}

.footer{

text-align:center;

padding:20px;

color:#94a3b8;

font-size:14px;

}

.small-text{
color:#94a3b8;
font-size:14px;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("🧠 COGNI AI")

    st.caption(
        "Enterprise Knowledge, Document & Vision Assistant"
    )

    st.markdown("---")

    st.subheader("⚙️ Mode")

    selected_mode = st.radio(
        "Select Mode",
        [
            "Chat",
            "Document Analysis",
            "Image Analysis"
        ]
    )

    st.session_state.mode = selected_mode

    st.markdown("---")

    st.subheader("📊 Statistics")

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

    st.subheader("🚀 Features")

    st.success("Gemini AI")
    st.success("Chat Assistant")
    st.success("Document Analysis")
    st.success("Image Understanding")
    st.success("Chat Export")

    st.markdown("---")

    if st.button("🗑 Clear Chat"):

        st.session_state.messages = []

        st.rerun()

# ==========================================
# HERO SECTION
# ==========================================

st.markdown("""
<div class='main-title'>
🧠 COGNI AI
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class='sub-title'>
Enterprise Knowledge, Document & Vision Assistant
</div>
""", unsafe_allow_html=True)

# ==========================================
# DASHBOARD METRICS
# ==========================================

m1,m2,m3,m4 = st.columns(4)

with m1:
    st.metric(
        "Model",
        "Gemini"
    )

with m2:
    st.metric(
        "Status",
        "Online"
    )

with m3:
    st.metric(
        "Mode",
        st.session_state.mode
    )

with m4:
    st.metric(
        "Version",
        "3.6"
    )

# ==========================================
# FEATURES SECTION
# ==========================================

st.markdown("## 🚀 Platform Capabilities")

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
        "⚡ Fast Responses"
    )


    # ==========================================
# DOCUMENT + IMAGE UPLOAD CENTER
# ==========================================

st.markdown("## 📂 Knowledge Center")

document_text = ""

if st.session_state.mode == "Document Analysis":

    uploaded_file = st.file_uploader(
        "Upload PDF, DOCX or TXT",
        type=[
            "pdf",
            "docx",
            "txt"
        ]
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

                    text = page.extract_text()

                    if text:
                        document_text += text + "\n"

            # DOCX
            elif uploaded_file.name.endswith(".docx"):

                doc = Document(
                    uploaded_file
                )

                for para in doc.paragraphs:

                    document_text += (
                        para.text + "\n"
                    )

            st.success(
                f"✅ Loaded: {uploaded_file.name}"
            )

            st.session_state.documents_loaded += 1

            with st.expander(
                "📄 Preview Document"
            ):

                st.write(
                    document_text[:3000]
                )

        except Exception as e:

            st.error(
                f"Document Error: {e}"
            )

# ==========================================
# IMAGE ANALYSIS
# ==========================================

elif st.session_state.mode == "Image Analysis":

    uploaded_image = st.file_uploader(
        "Upload Image",
        type=[
            "jpg",
            "jpeg",
            "png"
        ]
    )

    if uploaded_image:

        image = Image.open(
            uploaded_image
        )

        st.image(
            image,
            caption="Uploaded Image",
            use_container_width=True
        )

        analyze = st.button(
            "🔍 Analyze Image"
        )

        if analyze:

            with st.spinner(
                "Analyzing image..."
            ):

                try:

                    response = (
                        model.generate_content(
                            [
                                """
Analyze this image in detail.

Explain:

1. What is visible
2. Objects
3. People
4. Environment
5. Important observations
6. Any text present
                                """,
                                image
                            ]
                        )
                    )

                    st.success(
                        "Analysis Complete"
                    )

                    st.markdown(
                        f"""
<div class='bot-msg'>
🤖 {response.text}
</div>
                        """,
                        unsafe_allow_html=True
                    )

                    st.session_state.images_analyzed += 1

                except Exception as e:

                    st.error(
                        f"Image Error: {e}"
                    )

# ==========================================
# CHAT HISTORY
# ==========================================

st.markdown("""
<h2 style='font-size:40px;
font-weight:800;
margin-top:20px;'>
💬 AI Workspace
</h2>
""", unsafe_allow_html=True)

if len(st.session_state.messages) == 0:

    st.info(
        """
Welcome to COGNI AI.

You can:

• Ask questions
• Analyze PDFs
• Read DOCX files
• Read TXT files
• Analyze Images
• Export Conversations
        """
    )

# ==========================================
# DOWNLOAD CHAT
# ==========================================

if st.session_state.messages:

    chat_export = ""

    for msg in st.session_state.messages:

        chat_export += (
            f"{msg['role']} : "
            f"{msg['content']}\n\n"
        )

    st.download_button(
        label="💾 Download Conversation",
        data=chat_export,
        file_name=(
            "cogni_ai_chat.txt"
        ),
        mime="text/plain"
    )

# ==========================================
# DISPLAY MESSAGES
# ==========================================

for msg in st.session_state.messages:

    if msg["role"] == "user":

        st.markdown(
            f"""
<div class='user-msg'>
👤 {msg['content']}
</div>
            """,
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            f"""
<div class='bot-msg'>
🧠 {msg['content']}
</div>
            """,
            unsafe_allow_html=True
        )


        # ==========================================
# AI CHAT ENGINE
# ==========================================

question = st.chat_input(
    "Ask COGNI AI anything..."
)

if question:

    st.session_state.questions_asked += 1

    st.session_state.messages.append(
        {
            "role":"user",
            "content":question
        }
    )

    try:

        with st.spinner(
            "🧠 COGNI AI is thinking..."
        ):

            if (
                st.session_state.mode
                ==
                "Document Analysis"
            ):

                prompt = f"""
You are COGNI AI.

Use the uploaded document as
the primary source.

Document Content:

{document_text}

User Question:

{question}

Rules:

1. Answer from the document first.
2. If information is unavailable,
   clearly say so.
3. Keep answers professional.
"""

                response = (
                    model.generate_content(
                        prompt
                    )
                )

            else:

                prompt = f"""
You are COGNI AI.

You are an advanced enterprise AI assistant.

Provide:

- Professional answers
- Clear explanations
- Well formatted output
- Helpful examples

Question:

{question}
"""

                response = (
                    model.generate_content(
                        prompt
                    )
                )

            answer = response.text

    except Exception as e:

        answer = (
            f"Error: {str(e)}"
        )

    st.session_state.messages.append(
        {
            "role":"assistant",
            "content":answer
        }
    )

    st.rerun()

# ==========================================
# RECENT CHAT PREVIEW
# ==========================================

with st.sidebar:

    st.markdown("---")

    st.subheader(
        "🕒 Recent Messages"
    )

    if st.session_state.messages:

        recent = (
            st.session_state.messages[-5:]
        )

        for msg in recent:

            if (
                msg["role"]
                ==
                "user"
            ):

                st.caption(
                    "👤 "
                    +
                    msg["content"][:40]
                )

            else:

                st.caption(
                    "🧠 "
                    +
                    msg["content"][:40]
                )

    else:

        st.caption(
            "No conversation yet"
        )

# ==========================================
# SESSION DASHBOARD
# ==========================================

st.markdown("---")

st.markdown(
    "## 📈 Session Dashboard"
)

d1,d2,d3 = st.columns(3)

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

# ==========================================
# QUICK ACTIONS
# ==========================================

st.markdown(
    "## ⚡ Quick Actions"
)

q1,q2,q3,q4 = st.columns(4)

with q1:

    if st.button(
        "Explain AI"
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
        "Python Example"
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
        "Business Idea"
    ):

        st.session_state.messages.append(
            {
                "role":"user",
                "content":"Suggest a business idea"
            }
        )

        st.rerun()

with q4:

    if st.button(
        "Machine Learning"
    ):

        st.session_state.messages.append(
            {
                "role":"user",
                "content":"Explain Machine Learning"
            }
        )

        st.rerun()

# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    """
<div class='footer'>

COGNI AI Enterprise Platform

Powered by Gemini AI • Python • Streamlit

Enterprise Knowledge, Document & Vision Assistant

</div>
    """,
    unsafe_allow_html=True
)