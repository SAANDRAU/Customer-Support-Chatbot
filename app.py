import os
import streamlit as st
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai import ChatGoogleGenerativeAI

st.set_page_config(page_title="Customer Service Chat", page_icon="💬", layout="centered")
st.title("💬 Chat with Customer Service")
st.caption("Ask a question about your problem and get help based on our customer support guide.")

load_dotenv()

PDF_PATH = r'C:\Users\usaan\Saandra_FuturaLabs_Practice\Projects\Customer-Support-RAG\customer_service_manual_detailed.pdf'
GREETING = "Hi, I'm a Customer Service bot! "

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    max_retries=3,
)

@st.cache_resource(show_spinner="Loading customer support guide...")
def load_guide_text():
    """Read the whole PDF once and keep the text in memory."""
    pages = PyPDFLoader(PDF_PATH).load()
    return "\n\n".join(page.page_content for page in pages)

try:
    guide_text = load_guide_text()
except Exception as e:
    st.error(f"Could not load the support guide: {e}")
    st.stop()

qa_prompt = ChatPromptTemplate.from_messages([
    ("system",
     "You are a customer service assistant. "
     "Use only the customer support guide below to answer the question. "
     "If the answer is not in the guide, say that you don't know. "
     "Use three sentences maximum and keep the answer concise. "
     "If the user complains, show empathy.\n\n"
     "Customer support guide:\n{context}"),
    MessagesPlaceholder("chat_history"),
    ("human", "{input}"),
])

chain = qa_prompt | llm | StrOutputParser()

def to_langchain_history(messages):
    """Convert Streamlit messages to LangChain messages (skips the greeting, last 10 turns only)."""
    history = []
    for m in messages[1:][-10:]:
        if m["role"] == "user":
            history.append(HumanMessage(content=m["content"]))
        else:
            history.append(AIMessage(content=m["content"]))
    return history

def generate_response(user_input, chat_history):
    return chain.invoke({
        "context": guide_text,
        "chat_history": chat_history,
        "input": user_input,
    })

def chat_to_markdown(messages):
    lines = []
    for m in messages:
        speaker = "You" if m["role"] == "user" else "Support Bot"
        lines.append(f"**{speaker}:** {m['content']}\n")
    return "\n".join(lines)

if "messages" not in st.session_state:
    st.session_state["messages"] = [{"role": "assistant", "content": GREETING}]

for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

user_input = st.chat_input("Type your message...")

if user_input and user_input.strip():
    chat_history = to_langchain_history(st.session_state["messages"])
    st.session_state["messages"].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching the support guide..."):
                bot_response = generate_response(user_input, chat_history)
            st.markdown(bot_response)
            st.session_state["messages"].append({"role": "assistant", "content": bot_response})
        except Exception as e:
            st.error(f"Something went wrong: {e}")

with st.sidebar:
    if st.button("Clear chat"):
        st.session_state["messages"] = [{"role": "assistant", "content": GREETING}]
        st.rerun()
    

