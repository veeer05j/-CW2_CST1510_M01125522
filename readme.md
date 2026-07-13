# CST1510 Coursework - Integrated Security & Analytics Dashboard
**Student Name:** [Your Name Here]
**Student ID:** M01125522
**Institution:** Middlesex University Mauritius

---


## 3. Setup and Installation

### Requirements
- Python 3.10 or higher.
- A valid Groq API Key.
- A Gmail account with an "App Password" enabled (for testing SMTP features).

### Installation Steps
1. **Extract the ZIP** or clone the repository to your local machine.
2. **Open a terminal** in the project root folder.
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt

# .streamlit/secrets.toml

GROQ_API_KEY = "your_groq_api_key_here"
EMAIL_USER = "your_test_email@gmail.com"
EMAIL_PASS = "your_gmail_app_password_here" ## EMAIL_PASS refers to a 16-digit Google App Password. It is required for Gmail SMTP access when 2FA is enabled. 

# how to run 
streamlit run Home.py

# How to Obtain the EMAIL_PASS using Google App Password for the email
The EMAIL_PASS required in the secrets.toml is a 16-character App Password. Follow these steps to generate one:

1.Log in to your Google Account.
2.Go to Security settings.
3.Ensure 2-Step Verification is turned ON (this is required by Google).
4.Search for "App passwords" in the top search bar.
5.Under "App name," enter a name (e.g., Streamlit Coursework).
6.Click Create.
7.Copy the 16-character code displayed in the yellow box.
8.Paste this code into the EMAIL_PASS field in your .streamlit/secrets.toml file (remove any spaces).
