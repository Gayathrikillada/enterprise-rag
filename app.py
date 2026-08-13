import streamlit as st

from chat import retrieve_documents, generate_answer
from users import USERS
from guardrails import is_question_in_scope
from pii_guard import detect_pii


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="NovaTech AI Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# CUSTOM DARK + COLORFUL UI
# =========================================================

st.markdown(
    """
    <style>

    /* =====================================================
       MAIN APPLICATION
       ===================================================== */

    .stApp {
        background:
            radial-gradient(
                circle at 10% 10%,
                #312e81 0%,
                transparent 30%
            ),
            radial-gradient(
                circle at 90% 20%,
                #581c87 0%,
                transparent 30%
            ),
            radial-gradient(
                circle at 50% 100%,
                #0f766e 0%,
                transparent 35%
            ),
            #050816;

        color: #f8fafc !important;
    }


    /* =====================================================
       GENERAL TEXT
       ===================================================== */

    .stApp p,
    .stApp span,
    .stApp label {
        color: #e2e8f0;
    }


    /* =====================================================
       MAIN TITLE
       ===================================================== */

    .main-title {
        text-align: center;

        font-size: 48px;

        font-weight: 900;

        background: linear-gradient(
            90deg,
            #22d3ee,
            #818cf8,
            #c084fc,
            #f472b6
        );

        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;

        margin-top: 15px;
        margin-bottom: 5px;
    }


    .subtitle {
        text-align: center;

        font-size: 18px;

        color: #cbd5e1 !important;

        margin-bottom: 35px;
    }


    /* =====================================================
       LOGIN CARD
       ===================================================== */

    .login-card {
        background: rgba(15, 23, 42, 0.96);

        padding: 35px;

        border-radius: 22px;

        border: 1px solid #6366f1;

        box-shadow:
            0 0 35px rgba(99, 102, 241, 0.25);

        max-width: 650px;

        margin: 20px auto;
    }


    .login-title {
        color: #a5b4fc !important;

        font-size: 26px;

        font-weight: 800;

        margin-bottom: 10px;
    }


    .login-description {
        color: #cbd5e1 !important;

        font-size: 15px;

        margin-bottom: 20px;
    }


    /* =====================================================
       INPUT BOXES
       ===================================================== */

    div[data-baseweb="input"] {
        background-color: #111827 !important;

        border: 1px solid #6366f1 !important;

        border-radius: 10px !important;
    }


    div[data-baseweb="input"] input {
        background-color: #111827 !important;

        color: #ffffff !important;

        -webkit-text-fill-color: #ffffff !important;
    }


    div[data-baseweb="input"] input::placeholder {
        color: #94a3b8 !important;
    }


    /* =====================================================
       CHAT INPUT
       ===================================================== */

    div[data-testid="stChatInput"] {
        background-color: #111827 !important;

        border: 1px solid #6366f1 !important;

        border-radius: 15px !important;
    }


    div[data-testid="stChatInput"] textarea {
        background-color: #111827 !important;

        color: #ffffff !important;

        -webkit-text-fill-color: #ffffff !important;
    }


    div[data-testid="stChatInput"] textarea::placeholder {
        color: #94a3b8 !important;
    }


    /* =====================================================
       BUTTONS
       ===================================================== */

    .stButton > button {
        width: 100%;

        background: linear-gradient(
            90deg,
            #4f46e5,
            #7c3aed,
            #db2777
        );

        color: #ffffff !important;

        border: none;

        border-radius: 12px;

        font-weight: 800;

        padding: 11px;

        transition: 0.3s;
    }


    .stButton > button:hover {
        background: linear-gradient(
            90deg,
            #06b6d4,
            #6366f1,
            #ec4899
        );

        box-shadow:
            0 0 20px rgba(99, 102, 241, 0.6);
    }


    /* =====================================================
       CHAT MESSAGES
       ===================================================== */

    div[data-testid="stChatMessage"] {
        background: rgba(15, 23, 42, 0.90) !important;

        border: 1px solid #334155;

        border-radius: 15px;

        padding: 14px;

        margin-bottom: 12px;
    }


    /* =====================================================
       ANSWER BOX
       ===================================================== */

    .answer-box {
        background: #111827;

        padding: 22px;

        border-radius: 15px;

        border-left: 5px solid #8b5cf6;

        box-shadow:
            0 0 20px rgba(139, 92, 246, 0.15);
    }


    .answer-box p {
        color: #f8fafc !important;

        font-size: 16px;

        line-height: 1.7;
    }


    /* =====================================================
       SOURCE CARDS
       ===================================================== */

    .source-card {
        background: #172554;

        padding: 12px 16px;

        border-radius: 10px;

        margin: 8px 0;

        border-left: 4px solid #22d3ee;

        color: #e0f2fe !important;
    }


    /* =====================================================
       SIDEBAR
       ===================================================== */

    section[data-testid="stSidebar"] {
        background:
            linear-gradient(
                180deg,
                #020617,
                #1e1b4b,
                #312e81,
                #581c87
            );
    }


    section[data-testid="stSidebar"] * {
        color: #ffffff !important;
    }


    /* =====================================================
       HEADINGS
       ===================================================== */

    h1 {
        color: #f8fafc !important;
    }


    h2 {
        color: #a5b4fc !important;
    }


    h3 {
        color: #c4b5fd !important;
    }


    /* =====================================================
       MARKDOWN TEXT
       ===================================================== */

    .stMarkdown p {
        color: #e2e8f0 !important;

        line-height: 1.6;
    }


    .stMarkdown strong {
        color: #ffffff !important;
    }


    /* =====================================================
       ALERTS
       ===================================================== */

    div[data-testid="stAlert"] {
        border-radius: 12px;
    }


    </style>
    """,
    unsafe_allow_html=True
)


# =========================================================
# SESSION STATE
# =========================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "role" not in st.session_state:
    st.session_state.role = ""


# =========================================================
# LOGIN PAGE
# =========================================================

if not st.session_state.logged_in:

    st.markdown(
        """
        <div class="main-title">
            🤖 NovaTech AI Assistant
        </div>

        <div class="subtitle">
            Your Secure Internal Company Knowledge Assistant
            <br>
            🔐 RBAC &nbsp; • &nbsp;
            🛡️ PII Protection &nbsp; • &nbsp;
            🧠 AI-Powered RAG
        </div>
        """,
        unsafe_allow_html=True
    )


    st.markdown(
    """
    <div class="login-card">
        <h2 class="login-title">🔐 Employee Login</h2>
        <p class="login-description">
            Login to access NovaTech's authorized
            internal company knowledge.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


    # -----------------------------------------------------
    # LOGIN INPUTS
    # -----------------------------------------------------

    username = st.text_input(
        "👤 Username",
        placeholder="Enter your username"
    )

    password = st.text_input(
        "🔑 Password",
        type="password",
        placeholder="Enter your password"
    )


    # -----------------------------------------------------
    # LOGIN BUTTON
    # -----------------------------------------------------

    if st.button("🚀 Login"):

        if username not in USERS:

            st.error("❌ Invalid username.")

        elif USERS[username]["password"] != password:

            st.error("❌ Invalid password.")

        else:

            st.session_state.logged_in = True

            st.session_state.username = username

            st.session_state.role = USERS[username]["role"]

            st.success("✅ Login successful!")

            st.rerun()


    st.stop()


# =========================================================
# USER INFORMATION
# =========================================================

username = st.session_state.username

role = st.session_state.role


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.markdown(
    """
    <h1 style="
        color:#ffffff;
        text-align:center;
    ">
        🏢 NovaTech
    </h1>
    """,
    unsafe_allow_html=True
)

st.sidebar.markdown("---")


st.sidebar.markdown(
    "### 👤 User Information"
)

st.sidebar.write(
    f"**Username:** {username}"
)

st.sidebar.write(
    f"**Role:** {role}"
)


st.sidebar.markdown("---")


st.sidebar.markdown(
    "### 🔐 Security Status"
)

st.sidebar.success(
    "🟢 RBAC Enabled"
)

st.sidebar.success(
    "🟢 PII Protection"
)

st.sidebar.success(
    "🟢 Guardrails Active"
)

st.sidebar.success(
    "🟢 RAG Enabled"
)


st.sidebar.markdown("---")


# =========================================================
# LOGOUT
# =========================================================

if st.sidebar.button("🚪 Logout"):

    st.session_state.logged_in = False

    st.session_state.username = ""

    st.session_state.role = ""

    st.rerun()


# =========================================================
# MAIN CHAT HEADER
# =========================================================

st.markdown(
    """
    <div class="main-title">
        💬 NovaTech AI
    </div>

    <div class="subtitle">
        Ask questions about your authorized company documents
    </div>
    """,
    unsafe_allow_html=True
)


# =========================================================
# CHAT INPUT
# =========================================================

question = st.chat_input(
    "✨ Ask something about NovaTech..."
)


# =========================================================
# PROCESS QUESTION
# =========================================================

if question:

    # =====================================================
    # DISPLAY USER QUESTION
    # =====================================================

    with st.chat_message(
        "user",
        avatar="👤"
    ):

        st.markdown(
            f"**You:** {question}"
        )


    # =====================================================
    # OUT-OF-SCOPE CHECK
    # =====================================================

    if not is_question_in_scope(question):

        with st.chat_message(
            "assistant",
            avatar="🤖"
        ):

            st.warning(
                "🛑 Out-of-scope question"
            )

            st.write(
                "I'm sorry, I can only answer questions "
                "related to NovaTech Solutions and its "
                "internal company documents."
            )

        st.stop()


    # =====================================================
    # PII CHECK
    # =====================================================

    pii_found = detect_pii(question)


    if pii_found:

        with st.chat_message(
            "assistant",
            avatar="🛡️"
        ):

            st.error(
                "🔒 Sensitive information detected."
            )

            st.write(
                "Please remove personal information "
                "before submitting the question."
            )

            st.write(
                "**Detected:**",
                ", ".join(pii_found)
            )

        st.stop()


    # =====================================================
    # RETRIEVE AUTHORIZED DOCUMENTS
    # =====================================================

    with st.spinner(
        "🔎 Searching authorized company documents..."
    ):

        documents = retrieve_documents(
            question,
            role
        )


    # =====================================================
    # GENERATE ANSWER
    # =====================================================

    with st.spinner(
        "🧠 NovaTech AI is generating your answer..."
    ):

        answer = generate_answer(
            question,
            documents
        )


    # =====================================================
    # DISPLAY ANSWER
    # =====================================================

    with st.chat_message(
        "assistant",
        avatar="🤖"
    ):

        st.markdown(
            '<div class="answer-box">',
            unsafe_allow_html=True
        )

        st.markdown(
            answer
        )

        st.markdown(
            "</div>",
            unsafe_allow_html=True
        )


        # =================================================
        # DISPLAY SOURCES
        # =================================================

        if documents:

            st.markdown(
                "### 📚 Retrieved Sources"
            )


            for doc in documents:

                source = doc.payload.get(
                    "source",
                    "Unknown"
                )

                department = doc.payload.get(
                    "department",
                    "Unknown"
                )


                st.markdown(
                    f"""
                    <div class="source-card">
                        📄 <b>{source}</b>
                        &nbsp;&nbsp; | &nbsp;&nbsp;
                        🏢 <b>{department}</b>
                    </div>
                    """,
                    unsafe_allow_html=True
                )


        else:

            st.info(
                "📭 No authorized documents were found "
                "for this question."
            )