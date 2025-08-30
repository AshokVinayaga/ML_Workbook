from flask import Flask, render_template, request, jsonify
from transformers import pipeline
import datetime

# --- INTENT LABELS ---
INTENT_OPEN_BROWSER = "This is a command to open a web browser."
INTENT_TELL_TIME = "This is a request for the current time."

# --- 1. Initialize the Application and BOTH AI Models ---
print("Initializing Flask app and loading AI models...")
app = Flask(__name__)

# Model 1: The NLU Classifier
classifier = pipeline("zero-shot-classification", model="distilbert-base-uncased")
print("Classifier model loaded.")

# Model 2: The Chatbot
chatbot = pipeline("text-generation", model="microsoft/DialoGPT-medium")
print("Text generation (chatbot) model loaded. Initialization complete.")


# --- 2. Define Action Functions ---

def get_action_for_open_browser():
    return {"action": "open_url", "url": "https://www.google.com", "message": "Opening a new tab..."}

def get_action_for_search_web(command):
    query = None
    patterns = ["search for", "look up", "search", "open"]
    for p in patterns:
        if p in command:
            query = command.split(p, 1)[1].strip()
            if query: break
    
    if query:
        search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        return {"action": "open_url", "url": search_url, "message": f"Searching for '{query}'..."}
    return {"action": "talk", "message": "I can search, but I didn't understand what you want to search for."}

def get_action_for_tell_time():
    now = datetime.datetime.now().strftime("%I:%M %p")
    return {"action": "talk", "message": f"The current time is {now}."}


# --- THIS FUNCTION IS SIGNIFICANTLY IMPROVED ---
def get_conversational_response(command):
    """Generates a chat reply, with a safety net for bad/short responses."""
    
    # 1. Use max_new_tokens for better control, as suggested by the warning.
    pipeline_output = chatbot(command, max_new_tokens=50, num_return_sequences=1, pad_token_id=chatbot.tokenizer.eos_token_id)
    
    full_text = pipeline_output[0]['generated_text']
    reply = full_text.replace(command, "").strip()
    
    print(f"--> Raw chatbot reply: '{reply}'") # Debugging: see the raw output

    # 2. Add a safety net for short or unhelpful replies.
    # If the reply is less than 3 characters or just punctuation, use a canned response.
    if len(reply) < 3 or reply in ["?", "!", ".", "??"]:
        print("--> Reply was too short. Using a canned response.")
        # You can add more canned responses here for variety!
        canned_responses = [
            "I'm here and ready to help. What can I do for you?",
            "I'm not sure how to answer that, but I'm ready for your next command.",
            "Could you please rephrase that?",
        ]
        import random
        reply = random.choice(canned_responses)

    return {
        "action": "talk",
        "message": reply
    }


# --- 3. Define Web Routes (API Endpoints) ---

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/process-command', methods=['POST'])
def process_command():
    command = request.json['command'].lower()
    print(f"\nReceived command: '{command}'")
    
    action_response = None

    search_keywords = ["search for", "look up", "search","open"]
    if any(keyword in command for keyword in search_keywords) and len(command.split()) > 1:
        print("--> Keyword Match: Executing search command.")
        action_response = get_action_for_search_web(command)
    else:
        print("--> No keyword match. Trying action classifier...")
        intents = [INTENT_OPEN_BROWSER, INTENT_TELL_TIME]
        result = classifier(command, candidate_labels=intents)
        top_intent = result['labels'][0]
        top_score = result['scores'][0]
        
        print(f"--> AI Classifier detected: '{top_intent.split(' to ')[-1]}' (Score: {top_score:.4f})")
        
        if top_score > 0.85:
            if top_intent == INTENT_OPEN_BROWSER:
                action_response = get_action_for_open_browser()
            elif top_intent == INTENT_TELL_TIME:
                action_response = get_action_for_tell_time()
        else:
            print("--> Classifier confidence is low. Treating as conversation.")
            action_response = get_conversational_response(command)
            
    if not action_response:
        action_response = {"action": "talk", "message": "I'm not sure how to respond to that."}
        
    return jsonify(action_response)


# --- 4. Run the Application ---
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)