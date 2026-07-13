import streamlit as st
import time
from app_model.users import add_user
from app_model.db import get_connection
from otp import send_system_email


st.set_page_config(page_title="Terms of Agreement", page_icon="📄")

conn = get_connection()

if "registered" not in st.session_state:
    st.session_state["registered"] = False

if "terms_accepted" not in st.session_state:
    st.session_state["terms_accepted"] = False

if "pending_user" not in st.session_state:
    st.session_state["pending_user"] = None


# -----------------------------
# Only allow pending registrations
# -----------------------------
pending = st.session_state.get("pending_user")

if not pending:
    st.warning("No registration is in progress.")
    if st.button("Go to registration page"):
        st.switch_page("Home.py")
    st.stop()


# -----------------------------
# Page header
# -----------------------------
st.title("Terms of Agreement")
st.caption("Last updated: July 2, 2026")

# -----------------------------
# Show summary of pending registration
# -----------------------------
with st.expander("📋 Your registration details", expanded=False):
    st.write(f"**Username:** {pending['username']}")
    st.write(f"**Email:** {pending['email']}")
    st.write("**Password:** ●●●●●●●●●● (hidden for security)")
    st.caption("Click '✏️ Edit Details' below if you need to make changes.")

# -----------------------------
# Terms content
# -----------------------------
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

st.divider()

agree = st.checkbox(
    "I have read and agree to the Terms of Agreement above",
    key="terms_agreement_checkbox"
)

# -----------------------------
# Action buttons: Accept / Edit / Decline
# -----------------------------
col1, col2, col3 = st.columns(3)


# --- START OF "I AGREE" BUTTON BLOCK ---
with col1:
    # The button only becomes clickable if the 'agree' checkbox is checked
    if st.button("✅ I Agree", type="primary", disabled=not agree, key="accept_terms_button"):
        
        # 1. Retrieve the temporary registration data from session state
        pending = st.session_state.get("pending_user")

        if not pending:
            st.error("Your registration session has expired. Please start the registration again.")
            st.stop()

        # 2. Extract and clean the user data
        username = pending["username"].strip()
        email = pending["email"].strip()
        stored_hash = pending["password"]
        try:
            # 3. SAVE USER TO DATABASE AND TEXT FILE
            # Save to SQLite database
            add_user(conn, username, email, stored_hash)

            # Save to backup text file (DATA/users.txt)
            with open("DATA/users.txt", "a", encoding="utf-8") as file:
                file.write(f"{username},{email},{stored_hash}\n")

            
            email_subject = "Welcome to the System! 🚀"
            email_body = f"""
Hello {username},

Welcome! Your account has been successfully created in our system.

You can now log in to your dashboard to access all features. 
If you have any issues, please contact the system administrator on {st.secrets['EMAIL_USER']}.

Best regards,
System Admin Team
            """
            
            # This calls the secure function using st.secrets
            send_system_email(email, email_subject, email_body)

        except Exception as e:
            # If database saving fails (e.g. duplicate username/email)
            st.error("Registration could not be completed. The username or email may already exist.")
            st.stop()

        # 5. UPDATE SESSION STATE FOR SUCCESSFUL REGISTRATION
        st.session_state["registered"] = True
        st.session_state["terms_accepted"] = True
        st.session_state["username"] = username

        # 6. CLEAN UP TEMPORARY DATA
        # Clear sensitive registration data from memory
        st.session_state["pending_user"] = None
        st.session_state["register_password"] = ""
        st.session_state.pop("register_password_input", None)
        st.session_state.pop("confirm_password", None)
        st.session_state.pop("terms_agreement_checkbox", None)

        # 7. SUCCESS MESSAGE AND REDIRECT
        st.success(f"Registration successful! A welcome email has been sent to {email}.")
        time.sleep(1.5)
        st.switch_page("Home.py")
# --- END OF "I AGREE" BUTTON BLOCK ---

# ---------- Edit Details ----------

with col2:
    if st.button("❌ Decline", key="decline_terms_button"):
        # Discard pending registration completely
        st.session_state["pending_user"] = None
        st.session_state["registered"] = False
        st.session_state["terms_accepted"] = False
        st.session_state["register_password"] = ""

        st.session_state.pop("register_password_input", None)
        st.session_state.pop("confirm_password", None)
        st.session_state.pop("terms_agreement_checkbox", None)
        st.session_state.pop("editing_registration", None)

        st.warning("Registration cancelled. You must accept the terms to create an account.")
        time.sleep(1.5)
        st.switch_page("Home.py")

with col3:
    if st.button("✏️ Edit Details", key="edit_details_button"):
        # Keep pending_user data so it can be pre-filled on Home.py
        # Set a flag to indicate the user wants to edit their info
        st.session_state["editing_registration"] = True

        # Clear the password field so user re-enters it (for security)
        st.session_state["register_password"] = ""
        st.session_state.pop("register_password_input", None)
        st.session_state.pop("confirm_password", None)
        st.session_state.pop("terms_agreement_checkbox", None)

        st.info("Redirecting you back to update your details...")
        time.sleep(1)
        st.switch_page("Home.py")