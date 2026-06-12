import os
import sqlite3
import hashlib
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",  
    api_key=os.getenv("LLM_API_KEY", "your-actual-api-key-here") 
)

BANNED_KEYWORDS = ["hate", "abuse", "racist", "harass", "threaten", "criminal"]
DB_FILE = "app_history.db"

# --- RELATIONAL DATABASE PERSISTENCE LAYER ---

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # 1. Create Users Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)
    
    # 2. Create History Log Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            name TEXT,
            mode TEXT,
            text_output TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)
    
    # 3. Inject Permanent Global Guest Profile at ID 1 if missing
    cursor.execute("SELECT id FROM users WHERE id = 1")
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO users (id, username, password_hash) VALUES (1, 'guest_public_user', 'disabled_pass_hash')",
        )
        
    conn.commit()
    conn.close()

def register_user(username: str, password: str) -> bool:
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username.strip().lower(), hash_password(password))
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

def verify_user(username: str, password: str):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, username FROM users WHERE username = ? AND password_hash = ?",
        (username.strip().lower(), hash_password(password))
    )
    user = cursor.fetchone()
    conn.close()
    return user

def save_log_to_db(user_id: int, name: str, mode: str, text_output: str):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO history_log (user_id, name, mode, text_output) VALUES (?, ?, ?, ?)",
        (user_id, name, mode, text_output)
    )
    conn.commit()
    conn.close()

def load_history_from_db(user_id: int):
    init_db()  
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT name, mode, text_output FROM history_log WHERE user_id = ? ORDER BY id DESC",
        (user_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    return [{"name": row[0], "mode": row[1], "text": row[2]} for row in rows]

def clear_user_history(user_id: int):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM history_log WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()

def get_global_stats():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM history_log")
    total_generations = cursor.fetchone()[0]
    
    cursor.execute("SELECT name, COUNT(name) FROM history_log GROUP BY name ORDER BY COUNT(name) DESC LIMIT 1")
    top_name_row = cursor.fetchone()
    top_name = top_name_row[0] if top_name_row else "None yet"
    
    cursor.execute("SELECT mode, COUNT(mode) FROM history_log GROUP BY mode ORDER BY COUNT(mode) DESC LIMIT 1")
    top_mode_row = cursor.fetchone()
    top_mode = "Roasts 🔥" if top_mode_row and top_mode_row[0] == "roast" else "Compliments ✨" if top_mode_row else "None yet"
    
    conn.close()
    return total_generations, top_name, top_mode

init_db()

# --- CORE AI LOGIC CHANNELS ---

def validate_input(text: str) -> bool:
    for word in BANNED_KEYWORDS:
        if word in text.lower():
            return False
    return True

def generate_content(name: str, traits: str, mode: str, tone: str, platform: str) -> str:
    if not validate_input(traits) or not validate_input(name):
        return "⚠️ Safety Guardrail Flagged: The input contains prohibited terms. Please keep it clean and fun!"

    if mode.lower() == "roast":
        if tone == "Gentle Sarcasm":
            style_instruction = "You are a playful friend teasing someone lightly. Keep it soft, witty, and warm."
        elif tone == "Savage Stand-Up":
            style_instruction = "You are a sharp, hilarious stand-up comedian performing at a roast. Be brutally funny but maintain a good-natured vibe."
        else:
            style_instruction = "You are a corporate manager writing a passive-aggressive email. Use professional jargon to roast their habits hilariously."
        
        system_instruction = f"{style_instruction} Max 3 sentences."
        prompt = f"Write a roast for a person named {name} with these traits/habits: {traits}."
    else:
        if tone == "Uplifting Best Friend":
            style_instruction = "You are an incredibly energetic, hypeman best friend. Use exciting and loving language."
        elif tone == "Professional LinkedIn Endorsement":
            style_instruction = "Write a highly professional, over-the-top corporate recommendation letter praising their leadership skills and growth mindset."
        else:
            style_instruction = "Write a deeply thoughtful, beautifully worded, almost poetic compliment that sounds incredibly artistic."
            
        system_instruction = f"{style_instruction} Max 3 sentences."
        prompt = f"Give a beautiful compliment to a person named {name} with these positive traits: {traits}."

    if platform == "X / Twitter":
        system_instruction += " CRITICAL: Keep the output under 240 characters total and add 2 relevant hashtags."
    elif platform == "LinkedIn Post":
        system_instruction += " CRITICAL: Format it as a professional social media post with line breaks and appropriate emojis."
    elif platform == "Instagram / Snapchat Caption":
        system_instruction += " CRITICAL: Format this as a short, punchy caption. Keep it under 100 characters, use Gen-Z style humor/slang, and include 1-2 trending emojis."
    elif platform == "Reddit Post":
        system_instruction += " CRITICAL: Format this like a high-effort Reddit text post. Start with a clear title line (e.g., 'Title: ...') and separate the main body text with line breaks."
    elif platform == "WhatsApp Blast (Formatted)":
        system_instruction += " CRITICAL: Use aggressive WhatsApp markdown styling to maximize readability. Wrap key punchlines or headers in asterisks for *bold text* and use bullet points."

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",  
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": prompt}
            ],
            temperature=0.85 if mode.lower() == "roast" else 0.6,
            max_tokens=200
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Error connecting to the AI Engine: {str(e)}"