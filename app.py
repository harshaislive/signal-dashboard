import streamlit as st
import pandas as pd
from supabase import create_client, Client
import os

st.set_page_config(page_title="Signal Command Center", page_icon="📡", layout="wide")

# Static Login (as requested)
def check_password():
    def password_entered():
        if st.session_state["username"] == "harsha" and st.session_state["password"] == "harsha123":
            st.session_state["password_correct"] = True
            del st.session_state["password"]
            del st.session_state["username"]
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        st.text_input("Username", on_change=password_entered, key="username")
        st.text_input("Password", type="password", on_change=password_entered, key="password")
        return False
    elif not st.session_state["password_correct"]:
        st.text_input("Username", on_change=password_entered, key="username")
        st.text_input("Password", type="password", on_change=password_entered, key="password")
        st.error("😕 User not known or password incorrect")
        return False
    else:
        return True

if check_password():
    st.title("📡 Signal: Relationship Orchestration Dashboard")
    
    # Supabase Connection
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    
    if not url or not key:
        st.warning("Please configure SUPABASE_URL and SUPABASE_KEY in environment variables.")
    else:
        supabase: Client = create_client(url, key)
        
        # Sidebar Stats
        st.sidebar.header("System Status")
        st.sidebar.info("Worker Instance: Signal-VPS-01")
        
        # Tabs for different views
        tab1, tab2 = st.tabs(["📋 Review Queue", "✅ Approved Outreach"])
        
        with tab1:
            st.subheader("Pending Approval")
            # Fetch tasks awaiting review
            tasks = supabase.table("orchestration_tasks").select("*, deals_cache(*)").eq("status", "PENDING_REVIEW").execute()
            
            if not tasks.data:
                st.success("No leads pending review. You're all caught up!")
            else:
                for task in tasks.data:
                    with st.expander(f"Lead: {task['deals_cache']['person_name']} | {task['deals_cache']['collective_interest']}"):
                        col1, col2 = st.columns(2)
                        with col1:
                            st.write("**AI Synthesis:**")
                            st.info(task['deals_cache']['ai_synthesis'])
                            st.write(f"**Qualification Score:** {task['deals_cache']['qualification_score']}/100")
                        
                        with col2:
                            st.write("**Drafted Message:**")
                            st.code(task['template_name'])
                            st.json(task['payload'])
                        
                        if st.button(f"Approve {task['id']}", key=task['id']):
                            supabase.table("orchestration_tasks").update({"harsha_approval": True}).eq("id", task['id']).execute()
                            st.rerun()

        with tab2:
            st.subheader("Outreach History")
            fired = supabase.table("orchestration_tasks").select("*, deals_cache(*)").in_("status", ["FIRED", "APPROVED"]).limit(20).execute()
            if fired.data:
                df = pd.DataFrame(fired.data)
                st.table(df[['created_at', 'status', 'template_name']])
