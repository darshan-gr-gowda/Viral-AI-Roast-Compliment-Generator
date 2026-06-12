import streamlit as st
import urllib.parse
from generator import (
    generate_content, load_history_from_db, save_log_to_db, 
    register_user, verify_user, clear_user_history, get_global_stats
)

st.set_page_config(page_title="AI Roast & Compliment Engine", page_icon="🔥", layout="wide")

# --- INITIALIZE STATE ---
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
if "user_id" not in st.session_state:
    st.session_state["user_id"] = None  
if "username" not in st.session_state:
    st.session_state["username"] = ""
if "auth_view" not in st.session_state:
    st.session_state["auth_view"] = "landing"  # 'landing', 'login', 'signup', 'dashboard'

# --- CLEAN INTERFACE CSS ---
if st.session_state["auth_view"] != "dashboard":
    st.markdown("""
        <style>
            /* Hide sidebar completely on access screens */
            [data-testid="stSidebar"], [data-testid="stSidebarCollapseButton"] {
                display: none !important;
                width: 0px !important;
            }
            [data-testid="stAppViewMainPanel"] {
                width: 100% !important;
                max-width: 100% !important;
                margin-left: 0px !important;
            }
        </style>
    """, unsafe_allow_html=True)

st.markdown("""
    <style>
        .stButton button { 
            width: 100%; 
            border-radius: 10px; 
            font-weight: 600;
            transition: all 0.3s ease;
        }
        div[data-testid="stNotification"] { 
            border-radius: 10px; 
        }
        .premium-card {
            background: linear-gradient(145deg, #1e222b, #15181e);
            border: 1px solid #2e333d;
            border-radius: 16px;
            padding: 30px;
            margin: 10px 0px;
            box-shadow: 0 8px 24px rgba(0,0,0,0.2);
        }
    </style>
""", unsafe_allow_html=True)


# =====================================================================
# STATE 1: WELCOME SCREEN
# =====================================================================
if st.session_state["auth_view"] == "landing":
    st.write("##")
    st.markdown("<h1 style='text-align: center; font-size: 3rem; background: linear-gradient(45deg, #FF4B4B, #FF8F00); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>🔥 AI Roast & Compliment Engine ✨</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; font-size: 1.25rem; color: #A3A8B4; margin-bottom: 50px;'>Create funny roasts or nice compliments formatted perfectly for social media.</p>", unsafe_allow_html=True)
    
    _, center_layout_col, _ = st.columns([1, 5, 1])
    
    with center_layout_col:
        c1, c2 = st.columns(2, gap="large")
        
        with c1:
            st.markdown("""
            <div class='premium-card'>
                <h3 style='color: #FF8F00; margin-top:0;'>🔓 Try as Guest</h3>
                <p style='color: #E2E8F0; font-size: 0.95rem; line-height: 1.6;'>Jump straight into the app. Your history will be shared publicly on the community feed.</p>
                <br>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Continue as Guest 🚀", type="primary"):
                st.session_state["user_id"] = 1  
                st.session_state["username"] = "Guest"
                st.session_state["auth_view"] = "dashboard"
                st.rerun()
                
        with c2:
            st.markdown("""
            <div class='premium-card'>
                <h3 style='color: #FF4B4B; margin-top:0;'>🔐 Member Login</h3>
                <p style='color: #E2E8F0; font-size: 0.95rem; line-height: 1.6;'>Log in or sign up to get your own private history log and saved stats dashboard.</p>
                <br>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Sign In / Sign Up 🔑"):
                st.session_state["auth_view"] = "login"
                st.rerun()


# =====================================================================
# STATE 2: LOGIN SCREEN
# =====================================================================
elif st.session_state["auth_view"] == "login":
    _, center_col, _ = st.columns([1, 2, 1])
    with center_col:
        st.write("##")
        st.markdown("<h2 style='color: #FF4B4B;'>🔐 Sign In</h2>", unsafe_allow_html=True)
        st.write("Log in to access your private history and stats.")
        
        with st.form("centered_login_form"):
            username_input = st.text_input("Username:")
            password_input = st.text_input("Password:", type="password")
            submit_login = st.form_submit_button("Log In ⚡")
            
            if submit_login:
                if not username_input or not password_input:
                    st.warning("Please fill in all fields.")
                else:
                    user_record = verify_user(username_input, password_input)
                    if user_record:
                        st.session_state["logged_in"] = True
                        st.session_state["user_id"] = user_record[0]
                        st.session_state["username"] = user_record[1]
                        st.session_state["auth_view"] = "dashboard"
                        st.rerun()
                    else:
                        st.error("Invalid username or password.")
                        
        col_back, col_toggle = st.columns(2)
        with col_back:
            if st.button("⬅️ Back Home"):
                st.session_state["auth_view"] = "landing"
                st.rerun()
        with col_toggle:
            if st.button("Create an Account ✨"):
                st.session_state["auth_view"] = "signup"
                st.rerun()


# =====================================================================
# STATE 3: SIGNUP SCREEN
# =====================================================================
elif st.session_state["auth_view"] == "signup":
    _, center_col, _ = st.columns([1, 2, 1])
    with center_col:
        st.write("##")
        st.markdown("<h2 style='color: #FF8F00;'>✨ Create Account</h2>", unsafe_allow_html=True)
        st.write("Choose your details to sign up for a private account.")
        
        with st.form("centered_signup_form"):
            new_user = st.text_input("Choose Username:")
            new_pass = st.text_input("Choose Password:", type="password")
            submit_signup = st.form_submit_button("Sign Up 🛠️")
            
            if submit_signup:
                if not new_user or not new_pass:
                    st.warning("Please fill in all fields.")
                elif len(new_pass) < 4:
                    st.warning("Password must be at least 4 characters long.")
                else:
                    if register_user(new_user, new_pass):
                        st.success("Account created successfully! Redirecting to login...")
                        st.session_state["auth_view"] = "login"
                        st.rerun()
                    else:
                        st.error("This username is already taken.")
                        
        if st.button("⬅️ Back to Login"):
            st.session_state["auth_view"] = "login"
            st.rerun()


# =====================================================================
# STATE 4: MAIN APP DASHBOARD
# =====================================================================
elif st.session_state["auth_view"] == "dashboard":
    with st.sidebar:
        st.markdown("<h2 style='margin-bottom:0;'>👤 User Profile</h2>", unsafe_allow_html=True)
        st.markdown(f"Logged in as: **{st.session_state['username']}**")
        st.write("---")
        if st.button("Log Out 🚪", type="secondary"):
            st.session_state["logged_in"] = False
            st.session_state["user_id"] = None
            st.session_state["username"] = ""
            st.session_state["auth_view"] = "landing"
            st.rerun()

    saved_history = load_history_from_db(st.session_state["user_id"])
    roasts_stored = sum(1 for item in saved_history if item["mode"] == "roast")
    hearts_stored = sum(1 for item in saved_history if item["mode"] == "compliment")
    g_total, g_name, g_mode = get_global_stats()

    main_col, side_col = st.columns([2, 1], gap="large")

    with main_col:
        st.markdown("<h1 style='background: linear-gradient(45deg, #FF4B4B, #FF8F00); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom:0;'>🔥 AI Text Generator</h1>", unsafe_allow_html=True)
        st.write("---")

        # Metrics
        m1, m2 = st.columns(2)
        m1.metric("Your Roasts 🔥", roasts_stored)
        m2.metric("Your Compliments ✨", hearts_stored)
        st.write("---")

        # Inputs
        st.markdown("### 📋 Step 1: Enter Details")
        name = st.text_input("Target Name:", placeholder="e.g., Alex Carter")
        traits = st.text_area("Traits / Hobbies / Habits:", placeholder="e.g., Drinks too much coffee, always late, loves mechanical keyboards.")
        
        mode = st.radio("Choose Mode:", ("Roast Me! 🔥", "Compliment Me! ✨"), horizontal=True)
        
        st.write("##")
        st.markdown("### ⚙️ Step 2: Customize Style")
        col_left, col_right = st.columns(2)
        
        with col_left:
            if "Roast Me!" in mode:
                tone = st.selectbox(
                    "Tone Style:", 
                    ["Savage Stand-Up", "Gentle Sarcasm", "Corporate Passive-Aggressive", "Gordon Ramsay Kitchen", "Gen-Z Brainrot Slang"], 
                    key="r_tone"
                )
            else:
                tone = st.selectbox(
                    "Tone Style:", 
                    ["Uplifting Best Friend", "Professional LinkedIn Endorsement", "Poetic", "Over-Encouraging Gym Bro", "Hype-Man Commentary"], 
                    key="c_tone"
                )
                
        with col_right:
            platform = st.selectbox("Format For:", ["Standard Text", "X / Twitter", "LinkedIn Post", "Instagram / Snapchat Caption", "Reddit Post", "WhatsApp Blast"], key="p_layout")

        st.write("##")
        if st.button("Generate Text ⚡", type="primary"):
            if not name or not traits:
                st.warning("Please fill out both the Name and Traits fields first.")
            else:
                selected_mode = "roast" if "Roast" in mode else "compliment"
                spinner_msg = "Writing the roast... 🔪" if selected_mode == "roast" else "Writing the compliment... 💖"
                
                with st.spinner(spinner_msg):
                    result = generate_content(name, traits, selected_mode, tone, platform)
                
                st.session_state["advanced_output"] = result
                st.session_state["advanced_mode"] = selected_mode
                
                if "Safety Guardrail" not in result:
                    save_log_to_db(st.session_state["user_id"], name, selected_mode, result)
                    st.rerun()

        # Display Output Block
        if "advanced_output" in st.session_state:
            st.write("##")
            st.markdown("### 📋 Your AI Result")
            if st.session_state["advanced_mode"] == "roast":
                st.error(st.session_state["advanced_output"])
            else:
                st.success(st.session_state["advanced_output"])
                
            share_text = f'"{st.session_state["advanced_output"]}"'
            encoded_text = urllib.parse.quote(share_text)
            
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown(f"[🐦 Share on Twitter/X](https://twitter.com/intent/tweet?text={encoded_text})")
            with c2:
                st.markdown(f"[💬 Share on WhatsApp](https://api.whatsapp.com/send?text={encoded_text})")
            with c3:
                st.download_button(label="📥 Download as TXT", data=st.session_state["advanced_output"], file_name="generation.txt", mime="text/plain")
                
        st.write("---")
        st.markdown("### 🏆 Global App Stats")
        h1, h2, h3 = st.columns(3)
        h1.metric("Total Generated 🌍", g_total)
        h2.metric("Most Roasted Target 🎯", g_name)
        h3.metric("Most Popular Mode ⚖️", g_mode)

    # History Panel
    with side_col:
        if st.session_state["user_id"] == 1:
            st.markdown("### 🕒 Public Feed")
        else:
            st.markdown("### 🕒 Your History Log")
            
        if not saved_history:
            st.info("No logs saved yet.")
        else:
            if st.button("🗑️ Clear History Log"):
                clear_user_history(st.session_state["user_id"])
                st.success("History cleared.")
                st.rerun()
                
            st.write("---")
            for idx, item in enumerate(saved_history[:5]):
                icon = "🔥" if item["mode"] == "roast" else "✨"
                with st.expander(f"{icon} {item['name']} - Log #{idx+1}"):
                    st.write(item["text"])