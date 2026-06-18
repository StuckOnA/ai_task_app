from flask import Flask, render_template, request, jsonify, send_file
from groq import Groq
import edge_tts
import asyncio
import os
import re

app = Flask(__name__)

# Initialize Groq client
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_text = data.get('text', '').strip()

    if not user_text:
        return jsonify({'error': 'No text provided'}), 400

    try:
        system_prompt = "You are a pure translation tool. You MUST output ONLY the direct English translation of the user's input. Do not include internal thoughts, labels, preambles, or <think> tags."
        user_prompt = f"Translate the following to English. Output NOTHING other than the translation: {user_text}"
        
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            model="openai/gpt-oss-120b",
            temperature=0, 
        )
        
        response_text = chat_completion.choices[0].message.content
        cleaned_response = re.sub(r'<think>.*?</think>', '', response_text, flags=re.DOTALL)
        
        return jsonify({'response': cleaned_response.strip()})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/speak', methods=['POST'])
def speak():
    data = request.get_json()
    text = data.get('text', '').strip()
    voice = data.get('voice', 'en-US-AnaNeural')

    temp_audio_file = 'temp_speech.mp3'
    
    async def generate_speech():
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(temp_audio_file)
    
    try:
        asyncio.run(generate_speech())
        return send_file(temp_audio_file, mimetype='audio/mpeg')
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
