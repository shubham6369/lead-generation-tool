import pywhatkit as kit
import pandas as pd
import time
import os

def send_whatsapp_messages(csv_file, message_template):
    if not os.path.exists(csv_file):
        print(f"Error: {csv_file} not found.")
        return

    df = pd.read_csv(csv_file)
    
    for index, row in df.iterrows():
        name = row['Name']
        phone = str(row['Phone'])
        
        # Clean phone number (remove spaces, dashes, ensure it starts with country code)
        phone = phone.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
        
        if phone == "N/A" or not phone:
            print(f"Skipping {name}: No phone number.")
            continue
            
        # Ensure country code (Assumes India +91 if not present, change as needed)
        if not phone.startswith("+"):
            phone = "+91" + phone 

        message = message_template.replace("{name}", name)
        
        print(f"Sending message to {name} ({phone})...")
        
        try:
            # sendwhatmsg_instantly opens the browser and sends the message
            # It waits a few seconds for the page to load
            kit.sendwhatmsg_instantly(phone, message, wait_time=15, tab_close=True, close_time=3)
            print(f"Success: Message sent to {name}")
            time.sleep(5) # Wait before next message to avoid spam detection
        except Exception as e:
            print(f"Failed to send to {name}: {e}")

if __name__ == "__main__":
    # Example usage
    template = "Hello {name},\n\nI saw your business on Google Maps. We help companies like yours grow. Would you like to know more?\n\nRegards,\nLeadGen Agent"
    send_whatsapp_messages("leads.csv", template)
