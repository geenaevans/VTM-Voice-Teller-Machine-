import json
import speech_recognition as sr
from gtts import gTTS
from playsound import playsound
import os
from word2number import w2n

# Speak function
def speak(text, lang_code='en'):
    print(f"ATM says ({lang_code}): {text}")
    tts = gTTS(text=text, lang=lang_code)
    filename = "temp.mp3"
    tts.save(filename)
    playsound(filename)
    os.remove(filename)

# Listen function (user input - always English)
def listen():
    r = sr.Recognizer()
    with sr.Microphone(device_index=1) as source:  # adjust mic index
        r.adjust_for_ambient_noise(source, duration=1)
        print("🎤 Listening...")
        audio = r.listen(source, timeout=5, phrase_time_limit=5)
    try:
        text = r.recognize_google(audio, language='en-IN')
        print(f"You said: {text}")
        return text.lower()
    except sr.UnknownValueError:
        print("Could not understand. Please repeat.")
        return listen()
    except sr.RequestError:
        speak("Speech recognition service unavailable. Try again later.", 'en')
        return None

# Tamil and Hindi translations for system prompts
translations = {
    "welcome": {"en": "Welcome to the Voice Accessible ATM.",
                "ta": "வாய்ஸ் ஏடிஎம் வரவேற்கிறது.",
                "hi": "वॉइस एटीएम में आपका स्वागत है।"},
    "ask_id": {"en": "Please say your user ID.",
               "ta": "தயவுசெய்து உங்கள் பயனர் ஐடியை சொல்லுங்கள்.",
               "hi": "कृपया अपना उपयोगकर्ता आईडी बताइए।"},
    "invalid_id": {"en": "Invalid user ID. Please try again.",
                   "ta": "தவறான பயனர் ஐடி. மீண்டும் முயற்சிக்கவும்.",
                   "hi": "अमान्य उपयोगकर्ता आईडी। कृपया पुनः प्रयास करें।"},
    "menu": {"en": "Say: Check Balance, Withdraw, Deposit, or Exit.",
             "ta": "சொல்லுங்கள்: இருப்பை சரிபார்க்க, பணம் எடுக்க, பணம் செலுத்த அல்லது வெளியேறு.",
             "hi": "कहिए: बैलेंस जांचें, निकासी करें, जमा करें या बाहर निकलें।"},
    "check_balance": {"en": "Your current balance is {} rupees.",
                      "ta": "உங்கள் தற்போதைய இருப்பு {} ரூபாய்.",
                      "hi": "आपका वर्तमान बैलेंस {} रुपये है।"},
    "withdraw_amount": {"en": "Please say the amount to withdraw.",
                        "ta": "பணம் எடுக்க வேண்டிய தொகையை சொல்லுங்கள்.",
                        "hi": "निकासी की राशि बताइए।"},
    "deposit_amount": {"en": "Please say the amount to deposit.",
                       "ta": "செலுத்த வேண்டிய தொகையை சொல்லுங்கள்.",
                       "hi": "जमा करने की राशि बताइए।"},
    "insufficient": {"en": "Insufficient balance.",
                     "ta": "போதுமான இருப்பு இல்லை.",
                     "hi": "अपर्याप्त बैलेंस।"},
    "transaction_done": {"en": "Transaction complete. Your new balance is {} rupees.",
                         "ta": "பரிமாற்றம் முடிந்தது. உங்கள் புதிய இருப்பு {} ரூபாய்.",
                         "hi": "लेन-देन पूरा हुआ। आपका नया बैलेंस {} रुपये है।"},
    "thank_you": {"en": "Thank you for using our ATM. Goodbye!",
                  "ta": "எங்கள் ஏடிஎத்தை பயன்படுத்தியதற்கு நன்றி. விடைபெறுகிறோம்!",
                  "hi": "हमारे एटीएम का उपयोग करने के लिए धन्यवाद। अलविदा!"},
    "invalid_option": {"en": "Invalid option. Please try again.",
                       "ta": "தவறான விருப்பம். மீண்டும் முயற்சிக்கவும்.",
                       "hi": "अमान्य विकल्प। कृपया पुनः प्रयास करें।"}
}

# Load user data
with open("users.json", "r", encoding="utf-8") as f:
    users = json.load(f)

# Start ATM
speak(translations["welcome"]["en"], 'en')

while True:
    speak(translations["ask_id"]["en"], 'en')
    user_id = listen()

    if user_id in users:
        user_data = users[user_id]
        lang_code = user_data["language"]
        name = user_data["name"]
        balance = user_data["balance"]

        speak(f"{name}, " + translations["welcome"][lang_code], lang_code)

        while True:
            speak(translations["menu"][lang_code], lang_code)
            action = listen()

            if 'check' in action and 'balance' in action:
                speak(translations["check_balance"][lang_code].format(balance), lang_code)

            elif 'withdraw' in action:
                speak(translations["withdraw_amount"][lang_code], lang_code)
                amount_text = listen()
                try:
                    amount = w2n.word_to_num(amount_text)  # Convert words to numbers
                    if amount > balance:
                        speak(translations["insufficient"][lang_code], lang_code)
                    else:
                        balance -= amount
                        users[user_id]["balance"] = balance
                        speak(translations["transaction_done"][lang_code].format(balance), lang_code)
                except:
                    speak(translations["invalid_option"][lang_code], lang_code)

            elif 'deposit' in action:
                speak(translations["deposit_amount"][lang_code], lang_code)
                amount_text = listen()
                try:
                    amount = w2n.word_to_num(amount_text)
                    balance += amount
                    users[user_id]["balance"] = balance
                    speak(translations["transaction_done"][lang_code].format(balance), lang_code)
                except:
                    speak(translations["invalid_option"][lang_code], lang_code)

            elif 'exit' in action:
                speak(translations["thank_you"][lang_code], lang_code)
                break

            else:
                speak(translations["invalid_option"][lang_code], lang_code)
        break
    else:
        speak(translations["invalid_id"]["en"], 'en')

# Save updated balances
with open("users.json", "w", encoding="utf-8") as f:
    json.dump(users, f, indent=4, ensure_ascii=False)