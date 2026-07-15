import streamlit as st
from app_model.cyber import get_all_cyber_incidents
from app_model.it_tickets import get_all_it_tickets
from app_model.metadata import get_all_datasets_metadata
from app_model.db import get_connection
from app_model.users import addprofile_pic, getprofile_pic
import pandas as pd
import plotly.express as px
from groq import Groq
import io

client = Groq(api_key=st.secrets["GROQ_API_KEY"])

st.set_page_config(
    page_title="Dashboard",
    page_icon="📊",
    layout="wide")

if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if 'admin_logged_in' not in st.session_state:
    st.session_state['admin_logged_in'] = False

if not st.session_state['logged_in'] and not st.session_state['admin_logged_in']:
    st.warning("Please log in first")
    if st.button("Go to login page"):
        st.switch_page("home.py")
    st.stop()

conn = get_connection()

def ai_chatbox(data, key):
    st.subheader("🤖 Ask AI about this data")

    if f"messages_{key}" not in st.session_state:
        st.session_state[f"messages_{key}"] = []

    for message in st.session_state[f"messages_{key}"]:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    if prompt := st.chat_input("Ask something about this data...", key=f"chat_{key}"):
        st.session_state[f"messages_{key}"].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[
                            {"role": "system", "content": f"You are a helpful data analyst. Analyze this data and answer questions about it:\n{data.to_string()}"},
                            *st.session_state[f"messages_{key}"]
                        ]
                    )
                    answer = response.choices[0].message.content
                    st.write(answer)
                    st.session_state[f"messages_{key}"].append({"role": "assistant", "content": answer})
                except Exception as e:
                    st.error(f"Error: {e}")

with st.sidebar:
    if st.session_state.get('admin_logged_in'):
        st.write("👤 **Admin**")
        uploaded_pic = st.file_uploader("Upload Profile Picture", type=["png", "jpg", "jpeg"], key="admin_pic")
        if uploaded_pic:
            st.image(uploaded_pic, width=100)
            st.success("Profile picture updated!")
        if st.button("🔐 Back to Admin Panel"):
            st.switch_page("pages/Admin.py")
        if st.button("🚪 Logout Admin"):
            st.session_state['admin_logged_in'] = False
            st.switch_page("home.py")
    else:
        username = st.session_state.get('username', 'User')
        pic = getprofile_pic(conn, username)
        if pic:
            st.image(io.BytesIO(pic), width=100)
        else:
            st.write(f"👤 **{username}**")
        uploaded_pic = st.file_uploader("Upload Profile Picture", type=["png", "jpg", "jpeg"], key="user_pic")
        if uploaded_pic:
            pic_data = uploaded_pic.read()
            addprofile_pic(conn, username, pic_data)
            st.image(io.BytesIO(pic_data), width=100)
            st.success("Profile picture updated!")
        if st.button("🚪 Logout"):
            st.session_state['logged_in'] = False
            st.session_state['username'] = ''
            st.switch_page("home.py")
    st.divider()
    st.title("Navigation")
    with st.expander("📊 Dashboard", expanded=True):
        # ✅ FIXED: all options in a single list
        page = st.radio(
            "Select a section",
            ["🛡️ Cyber Incidents", "🎫 IT Tickets", "📊 Metadata"],
            label_visibility="collapsed"
        )

if page == "🛡️ Cyber Incidents":
    st.title("🛡️ Cyber Incidents")
    data = get_all_cyber_incidents(conn)
    data['timestamp'] = pd.to_datetime(data['timestamp'])
    show_all = st.checkbox('Show all data', value=True)

    if show_all:
        filtered_data = data
    else:
        col_filter1, col_filter2, col_filter3 = st.columns(3)
    
        with col_filter1:
            severity_ = st.selectbox('Severity Level', data['severity'].unique())
        with col_filter2:
            category_ = st.selectbox('Category', data['category'].unique())
        with col_filter3:
            status_ = st.selectbox('Status', data['status'].unique())

        filtered_data = data[
            (data['severity'] == severity_) &
            (data['category'] == category_) &
            (data['status'] == status_)
        ]

    col1, col2 = st.columns([1.5, 2])
    with col1:
        st.subheader("Incidents by Category")
        fig = px.bar(filtered_data['category'].value_counts().reset_index(),
                     x='category', y='count', color='category')
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.subheader("Incidents Over Time")
        fig2 = px.violin(filtered_data.sort_values('timestamp'),
                         x='timestamp', y='severity')
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Severity Distribution")
        fig3 = px.pie(data, names='severity')
        st.plotly_chart(fig3, use_container_width=True)
    with col4:
        st.subheader("Category vs Severity")
        fig4 = px.scatter(filtered_data, x='timestamp', y='category', color='severity')
        st.plotly_chart(fig4, use_container_width=True)

    st.subheader("Filtered Data")
    st.dataframe(filtered_data)
    ai_chatbox(filtered_data, "cyber")

elif page == "🎫 IT Tickets":
    st.title("🎫 IT Tickets")
    data = get_all_it_tickets(conn)
    data['created_at'] = pd.to_datetime(data['created_at'])
    show_all = st.checkbox('Show all data', value=True)

    if show_all:
        filtered_data = data
    else:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            status_ = st.selectbox('Status', data['status'].unique())
        with col2:
            assigned_to_ = st.selectbox('Assigned To', data['assigned_to'].unique())
        with col3:
            priority_ = st.selectbox('Priority Level', data['priority'].unique())
        with col4:
            resolution_time_hours_ = st.slider('Resolution Time (hours)', 0,
                                            int(data['resolution_time_hours'].max()),
                                            (0, int(data['resolution_time_hours'].max())))

        filtered_data = data[
            (data['status'] == status_) &
            (data['assigned_to'] == assigned_to_) &
            (data['priority'] == priority_) &
            (data['resolution_time_hours'].between(resolution_time_hours_[0], resolution_time_hours_[1]))
        ]

    col1, col2 = st.columns([1.5, 2])
    with col1:
        st.subheader("Tickets by Status")
        fig = px.pie(filtered_data, names='status', hole=0.4)
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.subheader("Resolution Time Over Time")
        fig2 = px.area(filtered_data.sort_values('created_at'),
                       x='created_at', y='resolution_time_hours')
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Priority Distribution")
        fig3 = px.bar(data['priority'].value_counts().reset_index(),
                      x='count', y='priority', orientation='h', color='priority')
        st.plotly_chart(fig3, use_container_width=True)
    with col4:
        st.subheader("Resolution Time by Priority")
        fig4 = px.box(data, x='priority', y='resolution_time_hours', color='priority')
        st.plotly_chart(fig4, use_container_width=True)

    st.subheader("Filtered Data")
    st.dataframe(filtered_data)
    ai_chatbox(filtered_data, "tickets")

elif page == "📊 Metadata":
    st.title("📊 Datasets Metadata")
    data = get_all_datasets_metadata(conn)
    data['upload_date'] = pd.to_datetime(data['upload_date'])

    show_all = st.checkbox('Show all data', value=True)

    if show_all:
        filtered_data = data
    else:
        col1, col2, col3 = st.columns(3)
        with col1:
            rows_range = st.slider("Rows Range", 0, int(data['rows'].max()), (0, int(data['rows'].max())))
        with col2:
            columns_range = st.slider("Columns Range", 0, int(data['columns'].max()), (0, int(data['columns'].max())))
        with col3:
            uploader_ = st.slider("Uploaded By", 0, len(data['uploaded_by'].unique()) - 1, 0)
            
        filtered_data = data[
            (data['rows'].between(rows_range[0], rows_range[1])) &
            (data['columns'].between(columns_range[0], columns_range[1]))&
            (data['uploaded_by'] == data['uploaded_by'].unique()[uploader_])
        ]
    col1, col2 = st.columns([1.5, 2])
    with col1:
        st.subheader("Rows per Dataset")
        fig = px.funnel(filtered_data, x='rows', y='name')
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.subheader("Columns per Dataset")
        fig2 = px.scatter(filtered_data, x='name', y='columns', size='rows', color='name')
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Uploads Over Time")
        fig3 = px.line(data.sort_values('upload_date'), x='upload_date', y='rows')
        st.plotly_chart(fig3, use_container_width=True)
    with col4:
        st.subheader("Uploaded By Distribution")
        fig4 = px.pie(data, names='uploaded_by')
        st.plotly_chart(fig4, use_container_width=True)

    st.subheader("Filtered Data")
    st.dataframe(filtered_data)
    ai_chatbox(filtered_data, "metadata")