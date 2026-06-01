# 🚀 Lead Generation + WhatsApp Outreach Agent

This AI agent automates the entire funnel: searching Google Maps, extracting business leads, and sending personalized WhatsApp messages.

## ✨ Features
- **Smart Scraping**: Extracts Name, Phone, and Website from Google Maps results.
- **Automated Messaging**: Uses `pywhatkit` to send messages via WhatsApp Web.
- **CSV Data Management**: Saves all leads to `leads.csv` for easy review and CRM import.

## 🛠️ Setup
1. **Prerequisites**:
   - Python 3.10+
   - Chrome Browser installed.
   - WhatsApp logged in on your default Chrome browser (WhatsApp Web).

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

## 🚀 How to Run
1. Start the main agent:
   ```bash
   python main.py
   ```
2. Follow the prompts:
   - Enter your target search (e.g., "Physiotherapists in Bangalore").
   - Set the number of leads to collect.
   - Approve the outreach step.

## 📁 File Structure
- `main.py`: The brain of the agent.
- `scraper.py`: Handles Google Maps data extraction.
- `whatsapp_bot.py`: Handles automated messaging.
- `leads.csv`: Where your leads are stored.

---

> [!CAUTION]
> **Important Note on WhatsApp Automation**: Automated bulk messaging can lead to your account being flagged or banned. Use this tool responsibly and avoid sending too many messages in a short time.
