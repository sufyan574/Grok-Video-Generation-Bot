# Grok Video Generator - Safe Edition 20

A standalone Python desktop application for automated video generation on Grok.com using Gradio and Selenium.

## ⚠️ Important Safety Warnings
- **TOS Compliance**: Use this tool at your own risk. Automated interaction with web services may violate Terms of Service.
- **Rate Limits**: Avoid generating more than 60-80 videos per day.
- **Delays**: The app implements random 20-40 second delays between generations to minimize the risk of detection/bans.
- **Max Batch**: Processing is limited to 20 prompts per session.

## Installation

1. **Install Python 3.8+**
2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Chrome Browser**: Ensure you have Google Chrome installed. The app will automatically manage ChromeDriver using `webdriver-manager`.

## Usage

1. Run the app:
   ```bash
   python app.py
   ```
2. Click **"Login with Google"**. A Chrome window will open. Complete the login flow on Grok.com.
3. Once logged in, return to the app UI.
4. Enter your prompts (one per line).
5. Configure Duration, Resolution, and Aspect Ratio.
6. Click **"Generate Videos"**.

Videos will be saved to your `Desktop/Grok_Videos/` folder.

## Building standalone EXE
To build a single executable file:
```bash
pip install pyinstaller
pyinstaller --onefile --windowed app.py
```
