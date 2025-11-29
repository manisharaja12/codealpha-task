from flask import Flask, render_template, request, jsonify
import json

app = Flask(__name__)

# Sample phishing examples data
phishing_examples = [
    {
        "id": 1,
        "type": "email",
        "subject": "Urgent: Verify Your Account",
        "sender": "security@paypaI.com",
        "content": "Your account will be suspended. Click here to verify immediately.",
        "red_flags": ["Misspelled domain (paypaI vs paypal)", "Urgency tactics", "Suspicious link"]
    },
    {
        "id": 2,
        "type": "website",
        "url": "https://amazom-security.com/login",
        "content": "Fake Amazon login page",
        "red_flags": ["Misspelled domain", "Non-HTTPS", "Poor design quality"]
    }
]

quiz_questions = [
    {
        "id": 1,
        "question": "What is the most common sign of a phishing email?",
        "options": ["Poor grammar", "Urgent language", "Suspicious links", "All of the above"],
        "correct": 3,
        "explanation": "Phishing emails often combine multiple red flags including poor grammar, urgent language, and suspicious links."
    },
    {
        "id": 2,
        "question": "What should you do if you receive a suspicious email?",
        "options": ["Click the link to verify", "Reply with your information", "Report it and delete", "Forward to friends"],
        "correct": 2,
        "explanation": "Always report suspicious emails to your IT department and delete them without clicking any links."
    },
    {
        "id": 3,
        "question": "Which of these email addresses is most likely to be legitimate?",
        "options": ["support@amaz0n.com", "noreply@amazon.com", "security@amazom.net", "admin@amazon-security.org"],
        "correct": 1,
        "explanation": "Legitimate companies use their official domain names. Look for misspellings like '0' instead of 'o' or extra words in the domain."
    },
    {
        "id": 4,
        "question": "What is spear phishing?",
        "options": ["Phishing using spears", "Targeted phishing attacks", "Phishing through social media", "Phishing via text messages"],
        "correct": 1,
        "explanation": "Spear phishing is a targeted attack where cybercriminals research specific individuals or organizations to create personalized, convincing messages."
    },
    {
        "id": 5,
        "question": "Which URL is safest to click?",
        "options": ["http://paypal.com-security.net", "https://www.paypal.com", "https://paypal-verification.com", "http://secure-paypal.org"],
        "correct": 1,
        "explanation": "Always verify the exact domain name. Legitimate PayPal uses 'paypal.com' with HTTPS. Be wary of domains with extra words or different extensions."
    },
    {
        "id": 6,
        "question": "What is a common tactic used in phishing emails?",
        "options": ["Creating a sense of urgency", "Using official logos", "Requesting personal information", "All of the above"],
        "correct": 3,
        "explanation": "Phishing emails often use multiple tactics: urgency to make you act quickly, official logos to appear legitimate, and requests for sensitive information."
    },
    {
        "id": 7,
        "question": "What should you check before entering login credentials on a website?",
        "options": ["The website design", "The URL and SSL certificate", "The loading speed", "The font style"],
        "correct": 1,
        "explanation": "Always verify the URL is correct and look for HTTPS with a valid SSL certificate (lock icon) before entering sensitive information."
    },
    {
        "id": 8,
        "question": "Which of these is NOT a red flag in an email?",
        "options": ["Generic greeting like 'Dear Customer'", "Request to verify account information", "Professional email signature", "Threats of account suspension"],
        "correct": 2,
        "explanation": "A professional email signature is actually a good sign. Red flags include generic greetings, requests for sensitive info, and threatening language."
    },
    {
        "id": 9,
        "question": "What is the best way to verify if an email from your bank is legitimate?",
        "options": ["Click the link in the email", "Reply to the email", "Contact the bank directly", "Check the sender's email address"],
        "correct": 2,
        "explanation": "Always contact your bank directly using official phone numbers or by logging into your account through their official website, not through email links."
    },
    {
        "id": 10,
        "question": "What is two-factor authentication (2FA) and why is it important?",
        "options": ["A backup password system", "An extra security layer requiring two forms of verification", "A way to reset passwords", "A type of encryption"],
        "correct": 1,
        "explanation": "2FA adds an extra security layer by requiring two forms of verification (like password + SMS code), making it much harder for attackers to access your accounts even if they have your password."
    }
]

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/training')
def training():
    return render_template('training.html')

@app.route('/quiz')
def quiz():
    return render_template('quiz.html')

@app.route('/examples')
def examples():
    return render_template('examples.html')

@app.route('/api/quiz-questions')
def get_quiz_questions():
    return jsonify(quiz_questions)

@app.route('/api/submit-quiz', methods=['POST'])
def submit_quiz():
    answers = request.json.get('answers', [])
    score = 0
    results = []
    
    for i, answer in enumerate(answers):
        correct = quiz_questions[i]['correct'] == answer
        if correct:
            score += 1
        results.append({
            'question': quiz_questions[i]['question'],
            'correct': correct,
            'explanation': quiz_questions[i]['explanation']
        })
    
    return jsonify({
        'score': score,
        'total': len(quiz_questions),
        'percentage': round((score / len(quiz_questions)) * 100),
        'results': results
    })

@app.route('/api/examples')
def get_examples():
    return jsonify(phishing_examples)

if __name__ == '__main__':
    app.run(debug=True)