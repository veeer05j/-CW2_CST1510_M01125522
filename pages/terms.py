import streamlit as st
import time

st.set_page_config(page_title="Terms of Agreement", page_icon="📄")
if 'registered' not in st.session_state:
    st.session_state['registered'] = False

if not st.session_state['registered']: 
    st.warning("Please register first")
    if st.button("Go to registration page"):
        st.switch_page("home.py")
    st.stop()
st.title("Terms of Agreement")
st.caption("Last updated: July 2, 2026")

terms_text = """
### 1. Acceptance of Terms
By creating an account and using this application ("the Service"), you agree to be bound by these Terms of Agreement ("Terms"). If you do not agree to these Terms, you must not register for or use the Service.

### 2. Eligibility
You must be at least 13 years of age to use this Service. By registering, you represent and warrant that you meet this requirement and that all information you provide during registration is accurate, current, and complete.

### 3. Account Registration and Security
You are responsible for maintaining the confidentiality of your username and password. You agree to notify us immediately of any unauthorized use of your account. We are not liable for any loss or damage arising from your failure to protect your login credentials. You agree not to share your account with others or create multiple accounts for abusive purposes.

### 4. Acceptable Use
You agree not to use the Service to:
- Violate any applicable local, state, national, or international law
- Upload or transmit malicious code, viruses, or harmful content
- Attempt to gain unauthorized access to other accounts or systems
- Harass, abuse, or harm another person
- Impersonate any person or entity, or misrepresent your affiliation

We reserve the right to suspend or terminate accounts that violate this section without prior notice.

### 5. Privacy and Data Collection
We collect and store information you provide during registration, including your username, email address, and a securely hashed version of your password. We do not store passwords in plain text. Your IP address may be logged for security purposes, including detecting suspicious login activity. We do not sell your personal information to third parties.

### 6. Password and Account Security Measures
For your protection, repeated failed login attempts may result in a temporary account lockout. You are encouraged to use a strong, unique password and to avoid reusing passwords from other services.

### 7. Termination
We reserve the right to suspend or terminate your account at our discretion, with or without notice, if we believe you have violated these Terms or engaged in conduct harmful to the Service or other users. You may also request deletion of your account at any time.

### 8. Disclaimer of Warranties
The Service is provided "as is" and "as available" without warranties of any kind, either express or implied. We do not guarantee that the Service will be uninterrupted, secure, or error-free.

### 9. Limitation of Liability
To the fullest extent permitted by law, we shall not be liable for any indirect, incidental, special, or consequential damages arising out of or related to your use of, or inability to use, the Service.

### 10. Changes to These Terms
We may update these Terms from time to time. Continued use of the Service after changes are posted constitutes your acceptance of the revised Terms. We encourage you to review this page periodically.

### 11. Contact
If you have questions about these Terms, please contact the site administrator through the support channels provided within the app.
"""

with st.container(height=400, border=True):
    st.markdown(terms_text)

st.markdown("---")

agree = st.checkbox("I have read and agree to the Terms of Agreement above")

if st.button("I Agree", disabled=not agree, type="primary"):
    st.success('Registration successful! Please log in to access Dashboard.')
    st.session_state['register_password'] = ''
    time.sleep(1.5)
    st.switch_page("Home.py")