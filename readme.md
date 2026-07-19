

## 3. Setup and Installation

1. **Create a virtual environment:**
   python -m venv venv

2. **Activate the environment:**
   - Windows: venv\Scripts\activate
   - Mac/Linux: source venv/bin/activate
   
### Requirements
- Python 3.10 or higher.
- A valid Groq API Key.
- A Gmail account with an "App Password" enabled (for testing SMTP features).

### Installation Steps
1. **Extract the ZIP** or clone the repository to your local machine.
2. **Open a terminal** in the project root folder.
3. **Install dependencies:**
   pip install -r requirements.txt

# How to create secrets.toml
Create a folder in the workspace named as  .streamlit.
Inside the folder create a file named as  secrets.toml.
Inside the secrets.toml file put these details:
GROQ_API_KEY = "your_groq_api_key_here"
EMAIL_USER = "your_test_email@gmail.com"
EMAIL_PASS = "your_gmail_app_password_here" ## EMAIL_PASS refers to a 16-digit Google App Password. It is required for Gmail SMTP access when 2FA is enabled. 

# how to run 
streamlit run Home.py

# How to Obtain the EMAIL_PASS using Google App Password for the email
The EMAIL_PASS required in the secrets.toml is a 16-character App Password. Follow these steps to generate one:

1. Log in to your Google Account.
2. Go to Security settings.
3. Ensure 2-Step Verification is turned ON (this is required by Google).
4. Search for "App passwords" in the top search bar.
5. Under "App name," enter a name (e.g., Streamlit Coursework).
6. Click Create.
7. Copy the 16-character code displayed in the yellow box.
8. Paste this code into the EMAIL_PASS field in your .streamlit/secrets.toml file (remove any spaces).
9. Copy your email address also into secrets.toml 
10. Here is the template: EMAIL_USER = "your_test_email@gmail.com"
EMAIL_PASS = "your_gmail_app_password_here"

# how to get the Groq api key

1. Create a Groq account
2. go on this page https://console.groq.com/keys after logging in
3. Click on create api key 
4. name the project and copy the api key
5. paste the api key 
6. here is the template:   GROQ_API_KEY = "your_groq_api_key_here"

# hoe to clone my repo
1. Copy the repo address found in my report
2. Return to VSCode and >git clone and past the repo address
3. Place in your working directory