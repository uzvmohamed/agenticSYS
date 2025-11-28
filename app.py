"""
Agent Interface - Chat with export capabilities
"""

import streamlit as st
import pandas as pd
from groq_interface import get_groq_response
from config import GROQ_API_KEY, GROQ_MODEL
import os
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
import io
from datetime import datetime
import json
from task_manager import load_tasks, save_tasks, add_tasks_from_prompt, update_task, delete_task
from task_parser import parse_tasks_with_groq

# Page config
st.set_page_config(
    page_title="Agent Interface",
    page_icon="🤖",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .response-area {
        border: 1px solid #ddd;
        border-radius: 8px;
        padding: 15px;
        background-color: #f9f9f9;
        height: 400px !important;
        max-height: 400px !important;
        overflow-y: auto !important;
        overflow-x: hidden;
        word-wrap: break-word;
        display: block;
    }
    .stButton > button {
        width: 100%;
    }
    /* Remove extra whitespace */
    .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
    }
    /* Make columns more compact */
    [data-testid="column"] {
        padding: 0 0.5rem;
    }
    /* Reduce spacing between elements */
    .element-container {
        margin-bottom: 0.5rem;
    }
    /* Make buttons more visible */
    .stButton > button {
        margin-top: 0.5rem;
        margin-bottom: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'conversation' not in st.session_state:
    st.session_state.conversation = []
if 'response_data' not in st.session_state:
    st.session_state.response_data = None
if 'tasks_edited' not in st.session_state:
    st.session_state.tasks_edited = False

# Header
st.markdown('<div class="main-header">🤖 Agent Interface</div>', unsafe_allow_html=True)

# Tabs
tab1, tab2 = st.tabs(["💬 Agent Chat", "📋 Task Manager"])

# Sidebar
with st.sidebar:
    st.title("⚙️ Settings")
    
    # API Key status
    if GROQ_API_KEY and GROQ_API_KEY != "GROQ_API_KEY" and len(GROQ_API_KEY) > 10:
        st.success("✅ Agent API Configured")
        # Only show partial key for security (first 4 and last 4 chars)
        st.caption(f"Key: {GROQ_API_KEY[:4]}...{GROQ_API_KEY[-4:]}")
    else:
        st.error("❌ API Key Missing")
        st.info("Set GROQ_API_KEY in .env file")
        st.caption("Get key from: https://console.groq.com/keys")
    
    st.divider()
    st.info(f"**Model:** {GROQ_MODEL}")
    
    st.divider()
    
    # Clear conversation
    if st.button("🗑️ Clear Conversation", use_container_width=True):
        st.session_state.conversation = []
        st.session_state.response_data = None
        st.rerun()
    
    # Export options
    st.divider()
    st.subheader("Export Options")
    export_format = st.selectbox(
        "Export Format",
        ["PDF", "Excel", "JSON", "Text"],
        key="export_format"
    )

# Tab 1: Agent Chat
with tab1:
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("Prompt Input")
        
        # User input
        user_input = st.text_area(
            "Enter your message:",
            height=150,
            placeholder="Ask anything... e.g., 'Create a 7-day study plan for Python' or 'List the top 10 programming languages'",
            key="user_input"
        )
        
        # Additional context/data input - in expander to save space
        with st.expander("📊 Data Input (Optional)", expanded=False):
            data_input = st.text_area(
                "Enter structured data (JSON, CSV, or plain text):",
                height=80,
                placeholder='{"items": ["item1", "item2"]} or CSV data...',
                key="data_input",
                help="Optional: Provide data that should be included in the response or exported"
            )
        
        # Button prominently placed right after input
        if st.button("🚀 Send to Agent", type="primary", use_container_width=True):
            if user_input.strip():
                with st.spinner("Getting response from Agent..."):
                    result = get_groq_response(user_input.strip(), data_input.strip() if data_input else None)
                    st.session_state.response_data = result
                    
                    # Use Groq to intelligently detect if this is a task/schedule request
                    try:
                        detection_prompt = f"""Analyze this user message and determine if it contains tasks, schedules, events, matches, appointments, or any time-based activities that should be tracked:

"{user_input.strip()}"

Respond with ONLY a JSON object:
- "is_task_request": true/false (true if it contains tasks/schedules/events to track)
- "reason": brief explanation

Example: {{"is_task_request": true, "reason": "User wants to watch football matches"}}
"""
                        detection_result = get_groq_response(detection_prompt)
                        detection_response = detection_result.get("response", "")
                        
                        # Try to parse JSON from response
                        import json
                        start = detection_response.find('{')
                        end = detection_response.rfind('}') + 1
                        if start >= 0 and end > start:
                            detection_data = json.loads(detection_response[start:end])
                            is_task_request = detection_data.get("is_task_request", False)
                        else:
                            # Fallback: check if response contains "true" or "false"
                            is_task_request = "true" in detection_response.lower() or '"is_task_request": true' in detection_response
                    except:
                        is_task_request = False
                    
                    # If it's a task/schedule request, try to extract tasks
                    if is_task_request:
                        try:
                            tasks = parse_tasks_with_groq(user_input.strip())
                            if tasks:
                                # Add tasks to manager
                                tasks_data = load_tasks()
                                existing_ids = [t.get("id", 0) for t in tasks_data.get("tasks", [])]
                                max_id = max(existing_ids, default=0)
                                
                                for i, task in enumerate(tasks):
                                    task["id"] = max_id + i + 1
                                    task["created"] = datetime.now().isoformat()
                                    tasks_data.setdefault("tasks", []).append(task)
                                
                                # Sort by datetime
                                tasks_data["tasks"].sort(key=lambda x: x.get("datetime", ""))
                                save_tasks(tasks_data)
                                st.success(f"✅ Added {len(tasks)} task(s) to Task Manager!")
                        except Exception as e:
                            st.warning(f"Could not parse tasks: {e}")
                    
                    # Add to conversation
                    st.session_state.conversation.append({
                        "user": user_input.strip(),
                        "assistant": result.get("response", ""),
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    })
                    st.rerun()
            else:
                st.warning("Please enter a message")

    with col2:
        st.subheader("📤 Agent Response")
        
        # Use text_area for better control and scrolling
        if st.session_state.response_data:
            response = st.session_state.response_data.get("response", "")
            
            # Display response in scrollable text area
            st.text_area(
                "Response:",
                value=response,
                height=400,
                disabled=True,
                key="response_display",
                label_visibility="collapsed"
            )
            
            # Show metadata
            if st.session_state.response_data.get("metadata"):
                with st.expander("🔍 View Metadata"):
                    st.json(st.session_state.response_data.get("metadata"))
            
            # Error handling
            if st.session_state.response_data.get("error"):
                st.error(f"Error: {st.session_state.response_data.get('error')}")
        else:
            # Empty state
            st.text_area(
                "Response:",
                value="👆 Send a message to see Agent's response here",
                height=400,
                disabled=True,
                key="response_empty",
                label_visibility="collapsed"
            )
        
        # Conversation history in expander to save space
        if st.session_state.conversation:
            with st.expander("💭 Conversation History", expanded=False):
                for i, msg in enumerate(reversed(st.session_state.conversation[-5:]), 1):
                    st.write(f"**Message {len(st.session_state.conversation) - i + 1}:**")
                    st.write(f"**You:** {msg['user']}")
                    st.write(f"**Agent:** {msg['assistant'][:300]}...")
                    st.caption(f"Time: {msg['timestamp']}")
                    st.divider()
    
    # Export Section
    st.divider()
    st.subheader("📥 Export Response")

if st.session_state.response_data:
    col_exp1, col_exp2 = st.columns([3, 1])
    
    with col_exp1:
        if export_format == "PDF":
            if st.button("📄 Generate PDF", type="primary", use_container_width=True):
                try:
                    buffer = io.BytesIO()
                    c = canvas.Canvas(buffer, pagesize=letter)
                    width, height = letter
                    
                    # Title
                    c.setFont("Helvetica-Bold", 20)
                    c.drawString(50, height - 50, "Agent Response")
                    c.setFont("Helvetica", 10)
                    c.drawString(50, height - 70, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                    
                    y = height - 100
                    
                    # User input
                    c.setFont("Helvetica-Bold", 14)
                    c.drawString(50, y, "User Input:")
                    y -= 20
                    c.setFont("Helvetica", 11)
                    user_text = st.session_state.conversation[-1]["user"] if st.session_state.conversation else "N/A"
                    for line in user_text.split('\n')[:10]:
                        c.drawString(50, y, line[:80])
                        y -= 15
                    
                    y -= 10
                    
                    # Response
                    c.setFont("Helvetica-Bold", 14)
                    c.drawString(50, y, "Agent Response:")
                    y -= 20
                    c.setFont("Helvetica", 10)
                    response_text = st.session_state.response_data.get("response", "")
                    for line in response_text.split('\n')[:40]:
                        if y < 100:
                            c.showPage()
                            y = height - 50
                        c.drawString(50, y, line[:80])
                        y -= 12
                    
                    c.save()
                    buffer.seek(0)
                    
                    st.success("PDF generated!")
                    st.download_button(
                        label="📥 Download PDF",
                        data=buffer,
                        file_name=f"agent_response_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        mime="application/pdf"
                    )
                except Exception as e:
                    st.error(f"Error: {e}")
        
        elif export_format == "Excel":
            if st.button("📊 Generate Excel", type="primary", use_container_width=True):
                try:
                    # Try to extract structured data from response
                    response_text = st.session_state.response_data.get("response", "")
                    
                    # Create DataFrame
                    # Try to parse as table/list
                    lines = response_text.split('\n')
                    data_rows = []
                    
                    for line in lines:
                        line = line.strip()
                        if line and (line.startswith('-') or line.startswith('•') or line[0].isdigit()):
                            # Extract item
                            item = line.lstrip('- •0123456789. ').strip()
                            if item:
                                data_rows.append({"Item": item, "Response": response_text[:100]})
                    
                    if not data_rows:
                        # Fallback: create simple table
                        data_rows = [
                            {"Field": "User Input", "Value": st.session_state.conversation[-1]["user"] if st.session_state.conversation else "N/A"},
                            {"Field": "Response", "Value": response_text[:500]},
                            {"Field": "Timestamp", "Value": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
                        ]
                    
                    df = pd.DataFrame(data_rows)
                    
                    # Create Excel in memory
                    buffer = io.BytesIO()
                    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                        df.to_excel(writer, index=False, sheet_name='Agent Response')
                    
                    buffer.seek(0)
                    
                    st.success("Excel file generated!")
                    st.download_button(
                        label="📥 Download Excel",
                        data=buffer,
                        file_name=f"agent_response_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
                except Exception as e:
                    st.error(f"Error: {e}")
                    import traceback
                    st.code(traceback.format_exc())
        
        elif export_format == "JSON":
            if st.button("📋 Generate JSON", type="primary", use_container_width=True):
                try:
                    json_data = {
                        "timestamp": datetime.now().isoformat(),
                        "user_input": st.session_state.conversation[-1]["user"] if st.session_state.conversation else "N/A",
                        "response": st.session_state.response_data.get("response", ""),
                        "metadata": st.session_state.response_data.get("metadata", {})
                    }
                    
                    json_str = json.dumps(json_data, indent=2)
                    
                    st.success("JSON generated!")
                    st.download_button(
                        label="📥 Download JSON",
                        data=json_str,
                        file_name=f"agent_response_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
                except Exception as e:
                    st.error(f"Error: {e}")
        
        elif export_format == "Text":
            if st.button("📝 Generate Text File", type="primary", use_container_width=True):
                try:
                    text_content = f"""Agent Response
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

User Input:
{st.session_state.conversation[-1]["user"] if st.session_state.conversation else "N/A"}

Agent Response:
{st.session_state.response_data.get("response", "")}
"""
                    
                    st.success("Text file generated!")
                    st.download_button(
                        label="📥 Download Text",
                        data=text_content,
                        file_name=f"agent_response_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                        mime="text/plain"
                    )
                except Exception as e:
                    st.error(f"Error: {e}")
    
    with col_exp2:
        st.write("")  # Spacing
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()
else:
    st.info("👆 Get a response from Agent first to export it")

# Tab 2: Task Manager
with tab2:
    st.subheader("Task Manager")
    st.caption("💡 Tip: Mention schedules, matches, or tasks in the main chat tab to automatically add them here")
    
    st.divider()
    
    # Display tasks table
    tasks_data = load_tasks()
    tasks_list = tasks_data.get("tasks", [])
    
    if tasks_list:
        # Convert to DataFrame for editing
        df_data = []
        for task in tasks_list:
            df_data.append({
                "ID": task.get("id"),
                "Description": task.get("description", ""),
                "Date/Time": task.get("datetime", ""),
                "Status": task.get("status", "pending")
            })
        
        df = pd.DataFrame(df_data)
        
        # Editable dataframe
        st.subheader("Tasks Table (Editable)")
        
        edited_df = st.data_editor(
            df,
            use_container_width=True,
            num_rows="dynamic",
            column_config={
                "ID": st.column_config.NumberColumn("ID", disabled=True),
                "Description": st.column_config.TextColumn("Description", width="large"),
                "Date/Time": st.column_config.TextColumn("Date/Time", width="medium"),
                "Status": st.column_config.SelectboxColumn(
                    "Status",
                    options=["pending", "in_progress", "completed", "cancelled"]
                )
            },
            key="tasks_editor"
        )
        
        # Save changes
        if st.button("💾 Save Changes", type="primary", use_container_width=True):
            # Update tasks from edited dataframe
            tasks_data["tasks"] = []
            for _, row in edited_df.iterrows():
                tasks_data["tasks"].append({
                    "id": int(row["ID"]),
                    "description": str(row["Description"]),
                    "datetime": str(row["Date/Time"]),
                    "status": str(row["Status"])
                })
            
            # Re-sort by datetime
            tasks_data["tasks"].sort(key=lambda x: x.get("datetime", ""))
            save_tasks(tasks_data)
            st.success("✅ Tasks saved!")
            st.rerun()
        
        # Delete selected tasks
        st.divider()
        st.subheader("Delete Tasks")
        delete_ids = st.multiselect(
            "Select tasks to delete:",
            options=[t.get("id") for t in tasks_list],
            format_func=lambda x: f"ID {x}: {next((t.get('description', '') for t in tasks_list if t.get('id') == x), '')}"
        )
        
        if st.button("🗑️ Delete Selected", type="secondary", use_container_width=True):
            if delete_ids:
                tasks_data["tasks"] = [t for t in tasks_data["tasks"] if t.get("id") not in delete_ids]
                save_tasks(tasks_data)
                st.success(f"✅ Deleted {len(delete_ids)} task(s)!")
                st.rerun()
        
        # Statistics
        st.divider()
        col_stat1, col_stat2, col_stat3, col_stat4 = st.columns(4)
        with col_stat1:
            st.metric("Total Tasks", len(tasks_list))
        with col_stat2:
            pending = len([t for t in tasks_list if t.get("status") == "pending"])
            st.metric("Pending", pending)
        with col_stat3:
            completed = len([t for t in tasks_list if t.get("status") == "completed"])
            st.metric("Completed", completed)
        with col_stat4:
            in_progress = len([t for t in tasks_list if t.get("status") == "in_progress"])
            st.metric("In Progress", in_progress)
    
    else:
        st.info("👆 Add tasks by entering a prompt above. Example: 'I will play football tomorrow at 9pm and study at 6pm'")
