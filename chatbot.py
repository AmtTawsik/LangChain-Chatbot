import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.runnables import RunnableBranch, RunnableParallel, RunnableLambda
from schemas import ChatResponse
from prompts import programming_prompt, math_prompt, general_prompt

load_dotenv()

PROGRAMMING_KEYWORDS = [
    "python", "java", "javascript", "code", "function", "class", "algorithm",
    "array", "loop", "debug", "error", "api", "sql", "database", "git",
    "html", "css", "react", "node", "typescript", "c++", "rust", "golang",
    "recursion", "stack", "queue", "linked list", "sorting", "binary"
]

MATH_KEYWORDS = [
    "math", "solve", "equation", "calculate", "integral", "derivative",
    "matrix", "vector", "probability", "statistics", "algebra", "geometry",
    "calculus", "fraction", "trigonometry", "logarithm", "prime", "factor",
    "polynomial", "limit", "sum", "proof", "theorem", "formula"
]


# simple keyword check - not perfect but works for most questions
def classify_topic(inputs: dict) -> dict:
    question = inputs["question"].lower()

    if any(kw in question for kw in PROGRAMMING_KEYWORDS):
        inputs["topic"] = "programming"
    elif any(kw in question for kw in MATH_KEYWORDS):
        inputs["topic"] = "math"
    else:
        inputs["topic"] = "general"

    return inputs


def build_chain():
    # using groq
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.4,
        api_key=os.getenv("GROQ_API_KEY")
    )

    # bind structured output

    llm_structured = llm.with_structured_output(ChatResponse)

    code_chain = programming_prompt | llm_structured
    maths_chain = math_prompt | llm_structured
    fallback_chain = general_prompt | llm_structured

    # RunnableBranch pick the right chain base on topic
    branch = RunnableBranch(
        (lambda x: x["topic"] == "programming", code_chain),
        (lambda x: x["topic"] == "math", maths_chain),
        fallback_chain
    )

    # run branch + topic extraction same time using RunnableParallel
    par = RunnableParallel(
        response=branch,
        topic=RunnableLambda(lambda x: x["topic"])
    )

    final = RunnableLambda(classify_topic) | par

    return final


chain = build_chain()


def get_response(question: str) -> dict:
    result = chain.invoke({"question": question})
    response: ChatResponse = result["response"]
    topic = result["topic"]

    return {
        "answer": response.answer,
        "summary": response.summary,
        "confidence": response.confidence,
        "category": response.category,
        "keywords": response.keywords,
        "followup_questions": response.followup_questions,
        "detected_topic": topic
    }
