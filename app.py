import gradio as gr
import random
import json
import subprocess

# ------------------ QUIZ DATA ------------------
quiz_data = {
    "AI": {
        "Beginner": [
            {
                "question": "Which of the following fields is AI most closely related to?",
                "options": ["Painting", "Philosophy", "Computer Science", "Civil Engineering"],
                "answer": "Computer Science"
            },
            {
                "question": "Which device commonly uses AI to provide voice-based assistance?",
                "options": ["Flash Drive", "Smart Speaker", "Printer", "Monitor"],
                "answer": "Smart Speaker"
            }
        ],
        "Intermediate": [
            {
                "question": "Which AI technique involves learning from labeled data?",
                "options": ["Unsupervised Learning", "Supervised Learning", "Reinforcement Learning", "Transfer Learning"],
                "answer": "Supervised Learning"
            },
            {
                "question": "What is 'feature extraction' in AI?",
                "options": ["Drawing graphs", "Removing variables", "Identifying relevant inputs", "Cleaning HTML tags"],
                "answer": "Identifying relevant inputs"
            }
        ],
        "Advanced": [
            {
                "question": "Which method helps prevent overfitting in deep learning models?",
                "options": ["Gradient Boosting", "Batch Normalization", "Data Augmentation", "Confusion Matrix"],
                "answer": "Data Augmentation"
            },
            {
                "question": "In reinforcement learning, what is the term for the reward signal?",
                "options": ["Loss function", "Policy", "Environment", "Reward Function"],
                "answer": "Reward Function"
            }
        ]
    }
}


# ------------------ STATE ------------------
user_state = {"level": None, "topic": "AI"}

# ------------------ OLLAMA CALL ------------------
def call_gemma(prompt):
    try:
        result = subprocess.run([
            "ollama", "run", "llama3"],
            input=prompt.encode('utf-8'),
            stdout=subprocess.PIPE
        )
        output = result.stdout.decode('utf-8')
        return output.strip()
    except Exception as e:
        return f"Error: {e}"

# ------------------ LOGIC FUNCTIONS ------------------
def determine_level(answers):
    score = sum(1 for a in answers if a)
    if score <= 2:
        level = "Beginner"
    elif score == 3 or score == 4:
        level = "Intermediate"
    else:
        level = "Advanced"
    user_state['level'] = level
    return f"You are at {level} level."


def get_explanation(topic):
    level = user_state['level']
    prompt = f"Explain {topic} to a {level} learner in simple terms."
    return call_gemma(prompt)

def get_quiz_text():
    topic = user_state['topic']
    level = user_state['level']
    
    if topic not in quiz_data or level not in quiz_data[topic] or not quiz_data[topic][level]:
        return "No quiz found for your current level. Please complete level assessment first."
    
    # Select random question instead of always first one
    q = random.choice(quiz_data[topic][level])
    formatted = f"{q['question']}\nOptions:\n" + "\n".join(q['options'])
    user_state['current_quiz'] = q
    return formatted

def check_answer_with_state(user_ans):
    if 'current_quiz' not in user_state:
        return "Please click 'Load Quiz' before submitting an answer."
    question_data = user_state['current_quiz']
    correct = question_data['answer']
    if user_ans == correct:
        return "✅ Correct!"
    else:
        prompt = f"Question: {question_data['question']}\nWhy is '{correct}' correct and not '{user_ans}'?"
        explanation = call_gemma(prompt)
        return f"❌ Incorrect.\n\n{explanation}"

def deep_dive(followup):
    topic = user_state['topic']
    level = user_state['level']
    prompt = f"Follow-up question from a {level} learner: {followup}"
    return call_gemma(prompt)

# ------------------ GRADIO UI ------------------
with gr.Blocks() as demo:
    gr.Markdown("## 🎓 Personalized Learning Assistant")

    with gr.Tab("1. Level Assessment"):
        gr.Markdown("### 🧠 Answer the questions below to assess your current AI knowledge level.")

        q1 = gr.Radio(
        ["Analog Input", "Artificial Intelligence", "Automatic Interface", "Advanced Internet"],
        label="1. What does AI stand for?"
        )

        q2 = gr.Radio(
        ["MS Paint", "Calculator", "Google Assistant", "Notepad"],
        label="2. Which is an example of AI?"
        )

        q3 = gr.Radio(
        ["Sorting Algorithms", "Gradient Boosting", "Supervised Learning", "Firewall Rules"],
        label="3. Which method is commonly used for training AI models?"
        )

        q4 = gr.Radio(
        ["Creating Spreadsheets", "Playing Music CDs", "Face Detection in Photos", "CD Burning"],
        label="4. Which task is AI best suited for?"
        )

        q5 = gr.Radio(
        ["Gradient Descent", "HTML Styling", "WiFi Configuration", "File Compression"],
        label="5. Which algorithm is used to optimize AI models?"
        )

        assess_btn = gr.Button("Assess Level")
        level_out = gr.Textbox()



    with gr.Tab("2. Learn Topic"):
        topic_dropdown = gr.Dropdown(
        choices=["Artificial Intelligence", "Machine Learning", "Neural Networks", "Natural Language Processing"],
        label="Choose a topic to learn"
        )
        explain_btn = gr.Button("Explain Topic")
        explain_out = gr.Textbox()


    with gr.Tab("3. Reinforce with Quiz"):
        quiz_display = gr.Textbox(label="Quiz Questions (Read only)", interactive=False)
        quiz_display_btn = gr.Button("Load Quiz")
        quiz_answer = gr.Textbox(label="Enter Your Answer")
        quiz_submit = gr.Button("Submit Answer")
        quiz_feedback = gr.Textbox()

    with gr.Tab("4. Deep Dive Q&A"):
        user_q = gr.Textbox(label="Ask a follow-up question")
        deep_ans = gr.Textbox()
        ask_btn = gr.Button("Get Answer")

    assess_btn.click(lambda a1, a2, a3, a4, a5: determine_level([
    a1 == "Artificial Intelligence",
    a2 == "Google Assistant",
    a3 == "Supervised Learning",
    a4 == "Face Detection in Photos",
    a5 == "Gradient Descent"
]), inputs=[q1, q2, q3, q4, q5], outputs=level_out)

# for the 1st page 
    explain_btn.click(fn=get_explanation, inputs=topic_dropdown, outputs=explain_out)

    quiz_display_btn.click(fn=get_quiz_text, outputs=quiz_display)

    quiz_submit.click(
        fn=check_answer_with_state,
        inputs=quiz_answer,
        outputs=quiz_feedback
    )

    ask_btn.click(fn=deep_dive, inputs=user_q, outputs=deep_ans)

if __name__ == "__main__":
    demo.launch()

