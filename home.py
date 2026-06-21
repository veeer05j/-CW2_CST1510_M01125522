import streamlit as st

st.set_page_config(
    page_title="Home Page", 
    page_icon="🏠", 
    layout="wide")

st.title("Welcome to the home page 🏠")

if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if st.button("Log in"):
    st.session_state['logged_in'] = True

if st.session_state['logged_in']:
    st.success("You are logged in")


st.session_state