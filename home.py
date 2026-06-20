import streamlit as st
from app_model.cyber import get_all_cyber_incidents
from app_model.it_tickets import get_all_it_tickets
from app_model.metadata import get_all_datasets_metadata
from app_model.db import get_connection
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Dashboard", page_icon="🏠", layout="wide")

conn = get_connection()

# ── Sidebar ──
with st.sidebar:
    st.title("Navigation")
    with st.expander("📊 Dashboard", expanded=False):
        page = st.radio("", ["🛡️ Cyber Incidents", "🎫 IT Tickets", "📊 Metadata"])

# ── Pages ──
if page == "🛡️ Cyber Incidents":
    st.title("🛡️ Cyber Incidents")
    data = get_all_cyber_incidents(conn)
    data['timestamp'] = pd.to_datetime(data['timestamp'])

    severity_ = st.selectbox('Severity Level', data['severity'].unique())
    filtered_data = data[data['severity'] == severity_]

    col1, col2 = st.columns([1.5, 2])
    with col1:
        st.subheader("Incidents by Category")
        fig = px.bar(filtered_data['category'].value_counts().reset_index(),
                     x='category', y='count', color='category')
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.subheader("Incidents Over Time")
        fig2 = px.line(filtered_data.sort_values('timestamp'),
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

elif page == "🎫 IT Tickets":
    st.title("🎫 IT Tickets")
    data = get_all_it_tickets(conn)
    data['created_at'] = pd.to_datetime(data['created_at'])

    priority_ = st.selectbox('Priority Level', data['priority'].unique())
    filtered_data = data[data['priority'] == priority_]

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

elif page == "📊 Metadata":
    st.title("📊 Datasets Metadata")
    data = get_all_datasets_metadata(conn)
    data['upload_date'] = pd.to_datetime(data['upload_date'])

    uploader_ = st.selectbox('Uploaded By', data['uploaded_by'].unique())
    filtered_data = data[data['uploaded_by'] == uploader_]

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

