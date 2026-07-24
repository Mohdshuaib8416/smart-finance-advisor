import streamlit as st
import pandas as pd
from google import genai

st.set_page_config(page_title="Smart Finance Advisor", layout="wide")

st.title("💡 Smart Finance Advisor using AI")
st.write("Upload your bank statement (CSV) to analyze spending and get personalized AI advice.")

# Get API key from Streamlit Secrets
api_key = st.secrets.get("GEMINI_API_KEY", "")

def categorize_transaction(desc: str) -> str:
    desc = str(desc).lower()
    if any(k in desc for k in ['groceries', 'mart', 'supermarket', 'food', 'restaurant', 'cafe']):
        return 'Food & Dining'
    elif any(k in desc for k in ['uber', 'fuel', 'gas', 'metro', 'cab', 'transit']):
        return 'Transportation'
    elif any(k in desc for k in ['netflix', 'spotify', 'cinema', 'movie', 'games']):
        return 'Entertainment'
    elif any(k in desc for k in ['electricity', 'water', 'rent', 'internet', 'bill']):
        return 'Utilities'
    elif any(k in desc for k in ['salary', 'freelance', 'refund', 'deposit']):
        return 'Income'
    else:
        return 'Miscellaneous'

uploaded_file = st.file_uploader("Upload Bank Statement (CSV)", type=["csv"])

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
        df.columns = [col.lower().strip() for col in df.columns]
        
        if 'description' in df.columns and 'amount' in df.columns:
            df['category'] = df['description'].apply(categorize_transaction)
            
            # Metrics
            total_spent = df[df['amount'] < 0]['amount'].sum()
            total_income = df[df['amount'] > 0]['amount'].sum()
            
            col1, col2 = st.columns(2)
            col1.metric("Total Income", f"${total_income:,.2f}")
            col2.metric("Total Expenses", f"${abs(total_spent):,.2f}")
            
            st.markdown("---")
            
            # Visualizations
            col_chart1, col_chart2 = st.columns(2)
            with col_chart1:
                st.subheader("Expenses by Category")
                summary_df = df.groupby("category")["amount"].sum().reset_index()
                st.bar_chart(summary_df.set_index("category"))
            
            with col_chart2:
                st.subheader("Transaction History")
                st.dataframe(df, use_container_width=True)
                
            st.markdown("---")
            
            # AI Insights
            st.subheader("🤖 AI-Powered Financial Insights")
            
            if not api_key:
                st.warning("Please configure your GEMINI_API_KEY in Streamlit Secrets.")
            else:
                if st.button("Generate AI Insights"):
                    with st.spinner("Analyzing your financial data..."):
                        client = genai.Client(api_key=api_key)
                        summary_text = summary_df.to_string(index=False)
                        
                        prompt = f"""
                        You are a professional financial advisor. Below is a summary of a user's recent spending transactions categorized by type:

                        {summary_text}

                        Please provide concise, actionable financial insights:
                        1. Identify key spending patterns or areas of high expenditure.
                        2. Suggest 2-3 practical budgeting/saving recommendations.
                        Keep the tone encouraging, concise, and direct.
                        """
                        
                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=prompt
                        )
                        st.info(response.text)
        else:
            st.error("CSV must contain 'description' and 'amount' columns.")
    except Exception as e:
        st.error(f"Error processing CSV: {e}")
