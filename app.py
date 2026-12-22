from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
from google import genai
from google.genai import types

# ==========================================
# 1. PAGE CONFIG & STYLING
# ==========================================
st.set_page_config(
    page_title="ReturnsIQ | AI Return Analytics",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    div[data-testid="stMetric"] {
        background-color: #1E222D;
        border: 1px solid #2E3440;
        padding: 15px 20px;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    div[data-testid="stMetric"] label {
        color: #8892B0 !important;
        font-size: 14px !important;
        font-weight: 600;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #64FFDA !important;
        font-size: 26px !important;
    }
    .main-header {
        background: linear-gradient(90deg, #1E1E2F 0%, #0F172A 100%);
        padding: 24px;
        border-radius: 14px;
        border: 1px solid #334155;
        margin-bottom: 20px;
    }
    .main-header h1 {
        color: #F8FAFC;
        margin: 0;
        font-size: 28px;
    }
    .main-header p {
        color: #94A3B8;
        margin-top: 5px;
        font-size: 14px;
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. DATA LOADING
# ==========================================
@st.cache_data
def generate_default_data():
    csv_path = Path(__file__).parent / "returns_data.csv"

    if csv_path.exists():
        return pd.read_csv(csv_path)

    st.error("Default dataset not found: returns_data.csv")
    return pd.DataFrame()

st.sidebar.markdown("### ⚙️ Control Panel")
uploaded_file = st.sidebar.file_uploader("Upload Return Records (CSV)", type=["csv"])
api_key = st.sidebar.text_input("Gemini API Key", type="password")

if uploaded_file is not None:
    try:
        raw_df = pd.read_csv(uploaded_file)
        st.sidebar.success("✅ Custom Dataset Loaded")
    except Exception as e:
        st.sidebar.error(f"Error loading file: {e}")
        raw_df = generate_default_data()
else:
    raw_df = generate_default_data()
    st.sidebar.info("💡 Using Default Dataset (250 Records)")

# ==========================================
# 3. INTERACTIVE DATA FILTERING
# ==========================================
st.markdown("""
    <div class="main-header">
        <h1>⚡ ReturnsIQ — AI Return & Defect Intelligence</h1>
        <p>Real-time analytics and generative AI root-cause analysis powered by Gemini 3.5 Flash-Lite.</p>
    </div>
""", unsafe_allow_html=True)
# Add Interactive Category Filter
if 'category' in raw_df.columns:
    categories = ["All Categories"] + list(raw_df['category'].dropna().unique())
    selected_cat = st.selectbox("🎯 Interactive Filter: Select Category", categories)
    
    if selected_cat != "All Categories":
        df = raw_df[raw_df['category'] == selected_cat]
    else:
        df = raw_df.copy()
else:
    df = raw_df.copy()

# ==========================================
# 4. DYNAMIC METRICS
# ==========================================
m1, m2, m3, m4 = st.columns(4)
total_returns = len(df)
top_reason = df['declared_reason'].mode()[0] if 'declared_reason' in df.columns and not df.empty else "N/A"
top_product = df['product_name'].mode()[0] if 'product_name' in df.columns and not df.empty else "N/A"
total_refund = df['item_price'].sum() if 'item_price' in df.columns else 0.00

m1.metric("Total Returns", total_returns)
m2.metric("Top Return Reason", top_reason)
m3.metric("Top Returned Item", top_product)
m4.metric("Revenue Impact", f"${total_refund:,.2f}")

st.markdown("---")

# ==========================================
# 5. HIGH-CONTRAST INTERACTIVE CHARTS
# ==========================================
c1, c2 = st.columns(2)

with c1:
    st.markdown("#### 📊 Return Drivers by Reason")
    if 'declared_reason' in df.columns and not df.empty:
        reason_counts = df['declared_reason'].value_counts().reset_index()
        reason_counts.columns = ['Reason', 'Count']
        fig_reasons = px.bar(
            reason_counts, x='Count', y='Reason', orientation='h',
            color='Reason',
            color_discrete_sequence=px.colors.qualitative.Bold,
            template='plotly_dark'
        )
        fig_reasons.update_layout(showlegend=False, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_reasons, use_container_width=True)

with c2:
    st.markdown("#### 🏷️ Return Distribution by Category")
    if 'category' in raw_df.columns:
        cat_counts = raw_df['category'].value_counts().reset_index()
        cat_counts.columns = ['Category', 'Count']
        fig_cat = px.pie(
            cat_counts, values='Count', names='Category', hole=0.5,
            color_discrete_sequence=px.colors.qualitative.Pastel,
            template='plotly_dark'
        )
        fig_cat.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_cat, use_container_width=True)

st.markdown("---")

# ==========================================
# 6. AI ROOT-CAUSE ENGINE
# ==========================================
st.markdown("### 🤖 AI Root-Cause & Action Plan Generator")
if 'product_name' in raw_df.columns:
    col_sel, col_btn = st.columns([3, 1])
    with col_sel:
        selected_prod = st.selectbox("Select Product for Analysis:", raw_df['product_name'].unique())
    with col_btn:
        st.write("")
        st.write("")
        analyze_btn = st.button("🔍 Run AI Diagnostics", use_container_width=True)

    if analyze_btn:
        if not api_key:
            st.warning("⚠️ Please provide your Gemini API Key in the sidebar.")
        else:
            product_df = raw_df[raw_df['product_name'] == selected_prod]
            comments = product_df['customer_comment'].dropna().tolist() if 'customer_comment' in product_df.columns else []
            reasons = product_df['declared_reason'].dropna().tolist() if 'declared_reason' in product_df.columns else []

            prompt = f"""
            Act as a Senior E-Commerce Quality Assurance Engineer.
            Analyze return dataset for product: '{selected_prod}'
            Declared Reasons: {reasons}
            Customer Feedback: {comments}

            Provide a structured markdown response with:
            - **Root Cause Diagnosis**: Core issue.
            - **Impact Severity**: High, Medium, or Low with justification.
            - **Supplier Action Items**: 3 actionable manufacturing/listing fixes.
            """

            try:
                client = genai.Client(api_key=api_key)
                with st.spinner("Generating AI Diagnostics..."):
                    res = client.models.generate_content(model='gemini-3.5-flash-lite', contents=prompt)
                    st.info(res.text)
            except Exception as e:
                st.error(f"API Error: {e}")

st.markdown("---")

# ==========================================
# 7. GROUNDED AI ASSISTANT
# ==========================================

# ==========================================
# 7. GROUNDED AI ASSISTANT
# ==========================================
with st.container():
    st.markdown("### 💬 Executive AI Returns Assistant")

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Welcome! Ask me anything about your product return patterns or quality metrics."
            }
        ]

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_input = st.chat_input(
        "Ask a question about your return dataset...",
        key="returns_assistant_chat"
    )

    if user_input:
        st.session_state.messages.append(
            {"role": "user", "content": user_input}
        )

        with st.chat_message("user"):
            st.markdown(user_input)

        if not api_key:
            with st.chat_message("assistant"):
                st.warning("Please provide your Gemini API Key in the sidebar to chat.")
        else:
            df_context = raw_df.drop(
                columns=['return_id'], errors='ignore'
            ).to_string(index=False)

            chat_prompt = f"""
            You are an AI Returns Assistant. Answer strictly using this dataset context:
            {df_context}

            Question: {user_input}
            """

            with st.chat_message("assistant"):
                try:
                    client = genai.Client(api_key=api_key)

                    with st.spinner("Analyzing..."):
                        res = client.models.generate_content(
                            model='gemini-3.5-flash-lite',
                            contents=chat_prompt
                        )

                        st.markdown(res.text)

                        st.session_state.messages.append(
                            {"role": "assistant", "content": res.text}
                        )

                except Exception as e:
                    st.error(f"Error: {e}")
