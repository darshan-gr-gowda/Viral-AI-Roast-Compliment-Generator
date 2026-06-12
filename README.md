Markdown
# 🔥 AI Roast & Compliment Engine ✨

A premium, modern Streamlit web application that uses AI to generate hilarious, customized roasts or highly motivating compliments formatted perfectly for social media sharing.

## 🚀 Features

- **Dual Modes:** Switch seamlessly between firing funny roasts or warming hearts with compliments.
- **Custom Tone Filters:** - *Roasts:* Savage Stand-Up, Gentle Sarcasm, Corporate Passive-Aggressive, Gordon Ramsay Kitchen, and Gen-Z Brainrot Slang.
  - *Compliments:* Uplifting Best Friend, Professional LinkedIn Endorsement, Poetic, Over-Encouraging Gym Bro, and Hype-Man Commentary.
- **Social Media Layouts:** Tailor your text output format instantly for Twitter/X, LinkedIn, Instagram/Snapchat, Reddit, or WhatsApp.
- **Authentication Gateway:** Sleek landing page featuring dynamic sidebar states—allowing users to continue instantly as a **Guest** or sign up for a secure **Private Member Space**.
- **Personal Vault & Stats:** Track your generation history metrics or check out the global app ecosystem statistics.

---

## 🛠️ Tech Stack

- **Frontend/UI:** Streamlit (with embedded HTML/CSS customizations)
- **Backend:** Python
- **Database:** SQLite3 (for secure user registration and generation logs storage)

---

## 📦 Installation & Setup

Follow these simple steps to get your local server up and running:

### 1. Clone or Open the Project Folder
Make sure all your source files (`app.py`, `generator.py`, etc.) are organized in your workspace directory.

### 2. Install Dependencies
Ensure you have Python installed, then run the following command in your terminal to install the necessary packages:
```bash
pip install streamlit
(Note: If you are using additional libraries like openai, google-generativeai, or requests inside your generator.py file, make sure to install them as well!)

3. Run the Application
Start your Streamlit app using the terminal command:

Bash
streamlit run app.py

4. Access the App
Open your web browser and navigate to the local server URL provided in your terminal (usually http://localhost:8501).

📂 Project Structure
Plaintext
├── app.py          # Main Streamlit UI state machine and custom styles
├── generator.py    # Core logic, database handlers, and AI generation pipelines
├── README.md       # Project documentation (this file!)
└── database.db     # Automatically generated SQLite database file

### 💡 Pro Tip for VS Code:
If you want to see how this looks while editing it, press **`Ctrl + Shift + V`** (or `Cmd + Shift + V` on Mac) inside VS Code to open a live preview of your Markdown file!