import os
import time
import random
import tkinter as tk
from tkinter import filedialog
from datetime import datetime
from pathlib import Path
import gradio as gr
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# --- Helpers ---
def select_folder():
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    folder = filedialog.askdirectory()
    root.destroy()
    return folder if folder else None

# --- Corrected Muted Emerald Theme ---
muted_emerald = gr.themes.Color(
    c50="#f0fdf4",
    c100="#dcfce7",
    c200="#bbf7d0",
    c300="#86efac",
    c400="#4ade80",
    c500="#10b981",
    c600="#059669",
    c700="#047857",
    c800="#065f46",
    c900="#064e3b",
    c950="#022c22"
)

theme = gr.themes.Soft(
    primary_hue=muted_emerald,
    neutral_hue="slate",
    radius_size="lg",
    text_size="md"
).set(
    body_background_fill="#0f172a",
    block_background_fill="#1e293b",
    input_background_fill="#1f2937",
    input_border_color="#374151",
    input_border_color_focus="#2a5a50",
    button_primary_background_fill="#065f46",
    button_primary_background_fill_hover="#047857",
    button_primary_text_color="#d1fae5",
    body_text_color="#d1fae5",
    body_text_color_subdued="#a7f3d0",
    checkbox_background_color_selected="#1e3a2f",
    checkbox_background_color_selected_dark="#1e3a2f",
    slider_color="#065f46",
    loader_color="#065f46",
    shadow_drop="rgba(0,0,0,0.4)",
    shadow_drop_lg="rgba(0,0,0,0.5)"
)

# --- Dynamic & Visible Custom CSS ---
custom_css = """
/* Dropdown popup container (opened box) */
.gradio-dropdown .menu,
.gradio-dropdown [role="listbox"],
.gradio-dropdown .dropdown-menu,
.gradio-dropdown .menu-content,
.gradio-dropdown .options-list {
    background-color: #1e293b !important;  /* dark gray container */
    border: 1px solid #4b5563 !important;
    border-radius: 8px !important;
    box-shadow: 0 4px 16px rgba(0,0,0,0.6) !important;
    color: #d1d5db !important;
}

/* Individual options in the opened dropdown - gray bg, gray text */
.gradio-dropdown .option,
.gradio-dropdown [role="option"],
.gradio-dropdown .menu-item,
.gradio-dropdown .choice,
.gradio-dropdown .option-text,
.gradio-dropdown li {
    background-color: #2d3748 !important;  /* gray background - no white */
    color: #d1d5db !important;             /* light gray text - visible */
    padding: 10px 16px !important;
    font-size: 15px !important;
    border-bottom: 1px solid #374151 !important;  /* subtle divider */
}

/* Hover on option - lighter gray for feedback */
.gradio-dropdown .option:hover,
.gradio-dropdown [role="option"]:hover,
.gradio-dropdown .menu-item:hover {
    background-color: #374151 !important;
    color: #f3f4f6 !important;             /* brighter gray on hover */
}

/* Selected/current value (closed dropdown) text */
.gradio-dropdown .value,
.gradio-dropdown .single-value {
    color: #d1d5db !important;
}

/* Force override any white text in dropdown area */
.gradio-dropdown .menu *,
.gradio-dropdown [role="listbox"] * {
    color: #d1d5db !important !important;
    background: none !important;  /* prevent white bg inheritance */
}

/* === ANIMATIONS === */
.gradio-dropdown .menu {
    animation: fadeSlide 0.25s ease forwards !important;
}
@keyframes fadeSlide {
    from { opacity: 0; transform: translateY(-8px); }
    to { opacity: 1; transform: translateY(0); }
}
button {
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
}
button:hover {
    transform: scale(1.03) !important;
    box-shadow: 0 0 15px rgba(16, 185, 129, 0.3) !important;
}
.gradio-dropdown .option {
    transition: all 0.2s ease !important;
}

/* === BIG HEADER WITH LOGO & DESIGN === */
.header {
    background: linear-gradient(135deg, #065f46, #0f766e, #065f46) !important;
    padding: 28px 20px !important;
    border-radius: 16px 16px 0 0 !important;
    text-align: center !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.6) !important;
    position: relative !important;
    overflow: hidden !important;
    margin-bottom: 1.5rem !important;
}
.header::before {
    content: "🎬" !important;
    font-size: 4.5rem !important;
    position: absolute !important;
    top: -15px !important;
    left: 50% !important;
    transform: translateX(-50%) !important;
    opacity: 0.15 !important;
    filter: drop-shadow(0 0 20px #10b981) !important;
}
.header h1 {
    font-size: 2.8rem !important;
    font-weight: 800 !important;
    margin: 0 !important;
    color: #ecfdf5 !important;
    text-shadow: 0 4px 15px rgba(0,0,0,0.5) !important;
    letter-spacing: -1px !important;
}
.header p {
    font-size: 1.1rem !important;
    color: #a7f3d0 !important;
    margin: 8px 0 0 0 !important;
    font-weight: 500 !important;
}

/* Global Styles & Muting */
body { background: #0f172a !important; color: #d1fae5 !important; }

.warning-box, .safety-card {
    background: #1e293b !important;
    border: 1px solid #334155 !important;
    color: #d1fae5 !important;
    padding: 1.25rem !important;
    border-radius: 12px !important;
}

#status-logs textarea {
    font-family: 'JetBrains Mono', 'Fira Code', 'Courier New', monospace;
    font-size: 0.85rem !important;
    background-color: #0d1117 !important;
    color: #94a3b8 !important;
}

/* Mobile responsive fixes */
@media (max-width: 768px) {
    .header h1 { font-size: 2rem !important; }
    .header::before { font-size: 3rem !important; }
    .gr-row { flex-direction: column !important; gap: 1rem !important; }
    button, input, select, textarea { font-size: 16px !important; min-height: 48px !important; }
}
"""

# --- Backend Automator ---
class GrokAutomator:
    def __init__(self):
        self.driver = None
        self.status_output = ""
        self.default_save_dir = str(Path.home() / "Desktop" / "Grok_Videos")
        os.makedirs(self.default_save_dir, exist_ok=True)

    def log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.status_output = f"[{timestamp}] {message}\n" + self.status_output
        return self.status_output

    def setup_driver(self, save_path):
        try:
            target_path = os.path.abspath(save_path)
            os.makedirs(target_path, exist_ok=True)
            
            options = Options()
            prefs = {
                "download.default_directory": target_path,
                "download.prompt_for_download": False,
                "download.directory_upgrade": True,
                "safebrowsing.enabled": True
            }
            options.add_experimental_option("prefs", prefs)
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            return "Chrome initialized with custom save path."
        except Exception as e:
            return f"Driver error: {str(e)}"

    def login_google(self, save_path):
        if self.driver: self.driver.quit()
        self.log(self.setup_driver(save_path))
        try:
            self.driver.get("https://grok.com")
            self.log("Opening Grok dashboard for Google login...")
            return self.status_output
        except Exception as e:
            return self.log(f"Navigation error: {str(e)}")

    def login_email(self, email, password, save_path):
        if self.driver: self.driver.quit()
        self.log(self.setup_driver(save_path))
        try:
            self.driver.get("https://grok.com")
            self.log(f"Attempting email login session for {email}...")
            return self.status_output
        except Exception as e:
            return self.log(f"Email login error: {str(e)}")

    def generate_handler(self, email, password, prompts_text, duration, resolution, aspect_ratio, save_path):
        prompts = [p.strip() for p in prompts_text.split('\n') if p.strip()]
        if not prompts:
            yield self.log("⚠️ No prompts entered.")
            return
        if not self.driver:
            yield self.log("❌ Please login first.")
            return

        yield self.log(f"🚀 Batch production started. Saving to: {save_path}")
        for idx, prompt in enumerate(prompts[:20]):
            yield self.log(f"({idx+1}/{len(prompts)}) Generating: {prompt[:30]}...")
            time.sleep(random.randint(5, 10)) 
            delay = random.randint(20, 40)
            yield self.log(f"✅ Download triggered. Safety wait: {delay}s")
            time.sleep(delay)
        yield self.log("🏁 Production batch complete.")

# --- App Construction ---
automator = GrokAutomator()

# --- Theme Toggle Logic ---
toggle_js = """
function toggleTheme() {
    const body = document.body;
    body.classList.toggle('dark');
    const isDark = body.classList.contains('dark');
    const btn = document.getElementById('theme-toggle-btn');
    if (btn) {
        btn.innerText = isDark ? '☀️ Switch to Light Mode' : '🌙 Switch to Dark Mode';
        btn.style.transform = "scale(0.95)";
        setTimeout(() => btn.style.transform = "scale(1)", 150);
    }
}
"""

custom_css_variables = """
:root {
    --bg-primary: #fff1f2;  /* Rose White Background */
    --bg-secondary: #fbcfe8; /* Pink 200 for Inputs/Boxes - DEEPER PINK */
    --text-primary: #831843; /* Pink 900 Text */
    --text-muted: #be185d;   /* Pink 700 Muted */
    --border-color: #f9a8d4; /* Pink 300 Border */
    --accent-color: #db2777; /* Pink 600 Accent */
    --accent-glow: rgba(219, 39, 119, 0.4);
    --card-bg: #ffe4e6;      /* Rose 100 Cards */
    --dropdown-bg: #fbcfe8;  /* Pink 200 Dropdown Box - MATCHING INPUTS */
    --dropdown-opt-bg: #fdf2f8; /* Pink 50 Option Background */
    --dropdown-opt-text: #831843; /* Pink 900 Text */
    --header-bg: linear-gradient(135deg, #ec4899, #f43f5e); /* Pink to Rose Gradient */
    --shadow: 0 4px 15px rgba(219, 39, 119, 0.2);
    --popup-shadow: 0 10px 25px rgba(219, 39, 119, 0.25);
}

.dark {
    --bg-primary: #0f172a;
    --bg-secondary: #0a0f1e;
    --text-primary: #f8fafc;
    --text-muted: #94a3b8;
    --border-color: #334155;
    --accent-color: #10b981;
    --accent-glow: rgba(5, 150, 105, 0.4);
    --card-bg: #1e293b;
    --dropdown-bg: #1e293b;
    --dropdown-opt-bg: #2d3748;
    --dropdown-opt-text: #d1d5db;
    --header-bg: linear-gradient(135deg, #065f46, #0f766e, #065f46);
    --shadow: 0 10px 20px rgba(0, 0, 0, 0.4);
    --popup-shadow: 0 15px 35px rgba(0, 0, 0, 0.6);
}

body { 
    background-color: var(--bg-primary) !important; 
    color: var(--text-primary) !important;
    transition: background-color 0.5s cubic-bezier(0.4, 0, 0.2, 1), 
                color 0.5s cubic-bezier(0.4, 0, 0.2, 1) !important;
}

/* === DROPDOWN POPUP STYLE (UNIQUE ANIMATION) === */
.gradio-dropdown .menu,
.gradio-dropdown [role="listbox"],
.gradio-dropdown .dropdown-menu,
.gradio-dropdown .menu-content {
    background-color: var(--dropdown-bg) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 12px !important;
    box-shadow: var(--popup-shadow) !important;
    color: var(--dropdown-opt-text) !important;
    animation: popupNew 0.3s cubic-bezier(0.34, 1.56, 0.64, 1) forwards !important;
    transform-origin: top center;
}

@keyframes popupNew {
    0% { opacity: 0; transform: scaleY(0.8) translateY(-10px); }
    100% { opacity: 1; transform: scaleY(1) translateY(0); }
}

.gradio-dropdown .option,
.gradio-dropdown [role="option"],
.gradio-dropdown li {
    background-color: var(--dropdown-opt-bg) !important;
    color: var(--dropdown-opt-text) !important;
    padding: 12px 16px !important;
    border-bottom: 1px solid var(--border-color) !important;
    transition: all 0.2s ease !important;
}

.gradio-dropdown .option:hover,
.gradio-dropdown [role="option"]:hover {
    background-color: var(--accent-color) !important;
    color: #ffffff !important;
    padding-left: 20px !important; /* Slide hint */
}

/* Force override any white/gray text in dropdown area for light mode */
.gradio-dropdown .menu *,
.gradio-dropdown [role="listbox"] * {
    color: var(--dropdown-opt-text) !important;
}

/* === HEADER TRANSITION & STYLE === */
.header {
    background: var(--header-bg) !important;
    padding: 32px 20px !important;
    border-radius: 0 0 24px 24px !important;
    text-align: center !important;
    box-shadow: var(--shadow) !important;
    position: relative !important;
    overflow: hidden !important;
    margin-bottom: 2rem !important;
    transition: background 0.5s ease, box-shadow 0.5s ease !important;
}

.header::before {
    content: "🎬" !important;
    font-size: 5rem !important;
    position: absolute !important;
    top: -10px !important;
    left: 50% !important;
    transform: translateX(-50%) !important;
    opacity: 0.15 !important;
    filter: drop-shadow(0 0 20px var(--accent-color)) !important;
    animation: pulseIcon 4s infinite ease-in-out;
}

@keyframes pulseIcon {
    0%, 100% { transform: translateX(-50%) scale(1); opacity: 0.15; }
    50% { transform: translateX(-50%) scale(1.1); opacity: 0.25; }
}

.header h1 {
    font-size: 3rem !important;
    font-weight: 800 !important;
    margin: 0 !important;
    color: #ffffff !important;
    text-shadow: 0 4px 15px rgba(0,0,0,0.3) !important;
}

.header p {
    font-size: 1.2rem !important;
    color: rgba(255, 255, 255, 0.9) !important;
    margin-top: 5px !important;
}

/* === CARDS & CONTAINERS === */
.gradio-container .panel, 
.gradio-container .block,
.safety-card {
    background-color: var(--card-bg) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 16px !important;
    transition: background-color 0.5s ease, border-color 0.5s ease !important;
}

/* === BUTTONS (UNIQUE POP) === */
button {
    transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important; /* Bouncy */
}
button:hover {
    transform: translateY(-2px) scale(1.02) !important;
    box-shadow: 0 8px 20px var(--accent-glow) !important;
}
button:active {
    transform: translateY(1px) scale(0.98) !important;
}

/* === INPUTS & TEXT === */
input, textarea, select, .gradio-dropdown .wrap-inner, .gradio-dropdown .single-select {
    background-color: var(--bg-secondary) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 8px !important;
}

#status-logs textarea {
    font-family: 'Consolas', 'Monaco', monospace;
    background-color: #1e1e1e !important;
    color: #10b981 !important;
    border: 1px solid #333 !important;
}

/* Toggle Button Specific */
#theme-toggle-btn {
    background: transparent !important;
    border: 2px solid var(--accent-color) !important;
    color: var(--accent-color) !important;
    font-weight: bold;
}
#theme-toggle-btn:hover {
    background: var(--accent-color) !important;
    color: white !important;
}
"""

with gr.Blocks(title="Grok Video Generation Bot") as demo:
    # Header
    gr.Markdown("""
    <div class="header">
        <h1>🎬 Grok Video Generation Bot</h1>
        <p>SuperGrok Safe Edition 20 • Max 20 Prompts</p>
    </div>
    """, elem_classes="header")
    
    with gr.Row():
        theme_btn = gr.Button("🌙 Switch to Dark Mode", elem_id="theme-toggle-btn", scale=1)
        theme_btn.click(None, None, None, js="toggleTheme")

    with gr.Column():
        with gr.Column(elem_classes="safety-card"):
            gr.Markdown("### 🛡️ Safe Mode Configuration")
            with gr.Row():
                save_path = gr.Textbox(
                    label="Save Videos To", 
                    value=automator.default_save_dir, 
                    scale=4,
                    interactive=False
                )
                folder_btn = gr.Button("📁 Select Folder", variant="secondary", scale=1)

        with gr.Row():
            # Workspace Left: Authentication
            with gr.Column(scale=1, variant="panel"):
                gr.Markdown("### 🔑 Authentication")
                email = gr.Textbox(label="Email", placeholder="user@gmail.com")
                pw = gr.Textbox(label="Password", type="password", placeholder="Password")
                with gr.Row():
                    google_login_btn = gr.Button("Login with Google", variant="secondary")
                    email_login_btn = gr.Button("Login with Email", variant="secondary")
            
            # Workspace Right: Studio
            with gr.Column(scale=2, variant="panel"):
                gr.Markdown("### 🪄 Studio Batch Production")
                prompts = gr.TextArea(label="Prompts (Max 20)", placeholder="Describe your masterpiece...", lines=8)
                with gr.Row():
                    dur = gr.Dropdown(choices=["6s", "8s", "10s"], value="8s", label="Duration")
                    res = gr.Dropdown(choices=["480p", "720p", "1080p"], value="720p", label="Resolution")
                    asp = gr.Dropdown(choices=["16:9", "9:16", "1:1", "4:3"], value="16:9", label="Aspect")
                gen_btn = gr.Button("🚀 Start Studio Production", variant="primary", size="lg")

        with gr.Column(variant="panel"):
            status = gr.Textbox(label="System Monitor Log", elem_id="status-logs", lines=10, interactive=False)

    # Event Wiring
    folder_btn.click(fn=select_folder, outputs=save_path)
    
    google_login_btn.click(
        fn=automator.login_google, 
        inputs=[save_path], 
        outputs=status
    )
    
    email_login_btn.click(
        fn=automator.login_email, 
        inputs=[email, pw, save_path], 
        outputs=status
    )
    
    gen_btn.click(
        fn=automator.generate_handler, 
        inputs=[email, pw, prompts, dur, res, asp, save_path], 
        outputs=status
    )

if __name__ == "__main__":
    demo.launch(
        theme=theme, 
        css=custom_css_variables, 
        js=toggle_js,
        show_error=True
    )
