from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

# CONFIGURATION (We will set these in Vercel later)
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "my_secret_password")
ACCESS_TOKEN = os.environ.get("ACCESS_TOKEN")
PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID")

@app.route("/", methods=["GET", "POST"])
def webhook():
    # 1. VERIFICATION (Meta checks if you are real)
    if request.method == "GET":
        if request.args.get("hub.verify_token") == VERIFY_TOKEN:
            return request.args.get("hub.challenge")
        return "Verification Failed", 403

    # 2. RECEIVING MESSAGES
    if request.method == "POST":
        data = request.get_json()
        
        # Check if it's a message (not a status update)
        if data.get("entry") and data["entry"][0].get("changes") and data["entry"][0]["changes"][0].get("value").get("messages"):
            
            # Extract the message details
            message_data = data["entry"][0]["changes"][0]["value"]["messages"][0]
            sender_id = message_data["from"]
            text_body = message_data["text"]["body"].lower()
            
            # 3. THE LOGIC (Your Brain)
            reply_text = "I didn't understand that."
            
            if "hello" in text_body:
                reply_text = "Welcome to the Zero-Naira Bot! 🇳🇬\nHow can I help?"
            elif "price" in text_body:
                reply_text = "Our prices start at ₦0.00 (Free!)."
                
            # 4. SEND REPLY (Call Meta API)
            send_whatsapp_message(sender_id, reply_text)
            
        return jsonify({"status": "success"}), 200

def send_whatsapp_message(recipient_id, text):
    url = f"https://graph.facebook.com/v17.0/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "messaging_product": "whatsapp",
        "to": recipient_id,
        "type": "text",
        "text": {"body": text}
    }
    requests.post(url, headers=headers, json=data)

if __name__ == "__main__":
    app.run(debug=True)