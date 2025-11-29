// Quiz functionality
let questions = [];
let currentQuestion = 0;
let userAnswers = [];
let quizStarted = false;

document.addEventListener('DOMContentLoaded', function() {
    loadQuiz();
    
    document.getElementById('next-btn').addEventListener('click', nextQuestion);
    document.getElementById('prev-btn').addEventListener('click', prevQuestion);
    document.getElementById('submit-btn').addEventListener('click', submitQuiz);
    document.getElementById('retake-btn').addEventListener('click', retakeQuiz);
});

async function loadQuiz() {
    try {
        const response = await fetch('/api/quiz-questions');
        questions = await response.json();
        userAnswers = new Array(questions.length).fill(null);
        displayQuestion();
        quizStarted = true;
    } catch (error) {
        console.error('Error loading quiz:', error);
        document.getElementById('quiz-questions').innerHTML = '<p>Error loading quiz. Please refresh the page.</p>';
    }
}

function displayQuestion() {
    if (questions.length === 0) return;
    
    const question = questions[currentQuestion];
    const questionsContainer = document.getElementById('quiz-questions');
    
    questionsContainer.innerHTML = `
        <div class="question-card">
            <h3>Question ${currentQuestion + 1} of ${questions.length}</h3>
            <p class="question-text">${question.question}</p>
            <div class="options">
                ${question.options.map((option, index) => `
                    <label class="option ${userAnswers[currentQuestion] === index ? 'selected' : ''}" 
                           onclick="selectAnswer(${index})">
                        <input type="radio" name="question${currentQuestion}" value="${index}" 
                               ${userAnswers[currentQuestion] === index ? 'checked' : ''}>
                        ${option}
                    </label>
                `).join('')}
            </div>
            <div class="progress-bar">
                <div class="progress" style="width: ${((currentQuestion + 1) / questions.length) * 100}%"></div>
            </div>
        </div>
    `;
    
    updateNavigation();
}

function selectAnswer(answerIndex) {
    userAnswers[currentQuestion] = answerIndex;
    
    // Update visual selection
    const options = document.querySelectorAll('.option');
    options.forEach((option, index) => {
        option.classList.toggle('selected', index === answerIndex);
    });
    
    updateNavigation();
}

function nextQuestion() {
    if (currentQuestion < questions.length - 1) {
        currentQuestion++;
        displayQuestion();
    }
}

function prevQuestion() {
    if (currentQuestion > 0) {
        currentQuestion--;
        displayQuestion();
    }
}

function updateNavigation() {
    const prevBtn = document.getElementById('prev-btn');
    const nextBtn = document.getElementById('next-btn');
    const submitBtn = document.getElementById('submit-btn');
    
    prevBtn.disabled = currentQuestion === 0;
    
    if (currentQuestion === questions.length - 1) {
        nextBtn.style.display = 'none';
        submitBtn.style.display = 'inline-block';
    } else {
        nextBtn.style.display = 'inline-block';
        submitBtn.style.display = 'none';
    }
    
    // Enable submit only if all questions are answered
    const allAnswered = userAnswers.every(answer => answer !== null);
    submitBtn.disabled = !allAnswered;
}

async function submitQuiz() {
    try {
        const response = await fetch('/api/submit-quiz', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ answers: userAnswers })
        });
        
        const results = await response.json();
        displayResults(results);
    } catch (error) {
        console.error('Error submitting quiz:', error);
        alert('Error submitting quiz. Please try again.');
    }
}

function displayResults(results) {
    document.getElementById('quiz-section').style.display = 'none';
    document.getElementById('results-section').style.display = 'block';
    
    const scoreDisplay = document.getElementById('score-display');
    const detailedResults = document.getElementById('detailed-results');
    
    let scoreClass = 'score-poor';
    let scoreMessage = 'Keep learning!';
    
    if (results.percentage >= 80) {
        scoreClass = 'score-excellent';
        scoreMessage = 'Excellent! You\'re well-prepared to identify phishing attempts.';
    } else if (results.percentage >= 60) {
        scoreClass = 'score-good';
        scoreMessage = 'Good job! Review the areas you missed.';
    }
    
    scoreDisplay.innerHTML = `
        <div class="score-display ${scoreClass}">
            <h2>Your Score: ${results.score}/${results.total} (${results.percentage}%)</h2>
            <p>${scoreMessage}</p>
        </div>
    `;
    
    detailedResults.innerHTML = results.results.map((result, index) => `
        <div class="result-item ${result.correct ? 'result-correct' : 'result-incorrect'}">
            <h4>Question ${index + 1}: ${result.correct ? '✅ Correct' : '❌ Incorrect'}</h4>
            <p><strong>Question:</strong> ${result.question}</p>
            <p><strong>Explanation:</strong> ${result.explanation}</p>
        </div>
    `).join('');
    
    // Scroll to results
    document.getElementById('results-section').scrollIntoView({ behavior: 'smooth' });
}

function retakeQuiz() {
    currentQuestion = 0;
    userAnswers = new Array(questions.length).fill(null);
    
    document.getElementById('quiz-section').style.display = 'block';
    document.getElementById('results-section').style.display = 'none';
    
    displayQuestion();
}

// Add CSS for progress bar
const style = document.createElement('style');
style.textContent = `
    .progress-bar {
        width: 100%;
        height: 10px;
        background-color: #e9ecef;
        border-radius: 5px;
        margin-top: 1rem;
        overflow: hidden;
    }
    
    .progress {
        height: 100%;
        background: linear-gradient(90deg, #667eea, #764ba2);
        transition: width 0.3s ease;
    }
    
    .score-excellent { background: #d4edda !important; }
    .score-good { background: #fff3cd !important; }
    .score-poor { background: #f8d7da !important; }
`;
document.head.appendChild(style);