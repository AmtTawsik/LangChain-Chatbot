# [LangChain Chatbot - RunnableBranch & RunnableParallel](https://langchain-chatbot-amt.streamlit.app)

This is my assignment project for Phitron where I built a chatbot using LangChain. The main goal was to use RunnableBranch for routing questions to different prompts and RunnableParallel to run things at the same time. I used Groq as the LLM because its free and fast.

---

## What it does

- Detects if your question is about programming, math, or something general
- Routes it to the right prompt using **RunnableBranch**
- Uses **RunnableParallel** to get the response and topic info at the same time
- Validates the output using a **Pydantic model** (so the response always has the same structure)
- Shows everything in a Streamlit chat UI

---

## Project Files

```
├── app.py           # streamlit UI
├── chatbot.py       # the main chain logic
├── prompts.py       # prompt templates for each topic
├── schemas.py       # pydantic response model
├── requirements.txt
├── .env.example
└── README.md
```

---

## How RunnableBranch works here

I first check what topic the question is about using a keyword list (not perfect but gets the job done). Then RunnableBranch routes to the right chain:

```python
branch = RunnableBranch(
    (lambda x: x["topic"] == "programming", code_chain),
    (lambda x: x["topic"] == "math", maths_chain),
    fallback_chain  # default if nothing matches
)
```

---

## How RunnableParallel works here

After the branch decides the chain, RunnableParallel runs both the response generation and the topic extraction at the same time instead of one after another:

```python
par = RunnableParallel(
    response=branch,
    topic=RunnableLambda(lambda x: x["topic"])
)
```

Both come back in one dictionary so I can use both in the UI.

---

## Pydantic Structured Output

Instead of using StrOutputParser I used `with_structured_output()` to make sure the LLM always returns data in the right format:

```python
class ChatResponse(BaseModel):
    answer: str
    summary: str
    confidence: float
    category: str
    keywords: List[str]
    followup_questions: List[str]
```

---

## How to run it

**1. Clone the repo**
```bash
git clone https://github.com/AmtTawsik/LangChain-Chatbot.git
cd LangChain-Chatbot
```

**2. Make a virtual environment**
```bash
python -m venv venv
venv\Scripts\activate
```

**3. Install packages**
```bash
pip install -r requirements.txt
```

**4. Add your API key**
```bash
copy .env.example .env
```
Then open `.env` and put your Groq API key in there. You can get one free at https://console.groq.com

**5. Run**
```bash
streamlit run app.py
```

---

## Try these questions

- "Explain how Python decorators work"
- "Solve x² - 5x + 6 = 0"
- "What is climate change?"
