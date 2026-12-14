# 💬 Customer Support Chatbot

A Streamlit chatbot that answers customer questions using a customer support guide (PDF). It is built with LangChain and Google Gemini. The full text of the guide is passed to the model with every question, so no vector database or embeddings are needed.

## Features

- Chat interface built with Streamlit's chat components
- Answers based **only** on the content of your support guide PDF
- Remembers the recent conversation, so follow-up questions work
- Short, empathetic replies (configurable in the system prompt)
- Clear chat button and chat download (`.md`) in the sidebar
- Friendly error messages for missing files and API problems

## How It Works

```
User question
      ↓
Recent chat history converted to LangChain messages
      ↓
Prompt = instructions + full PDF text + chat history + question
      ↓
Gemini generates an answer (via LangChain)
      ↓
Answer is shown and saved in session state
```

1. The PDF is read once with `PyPDFLoader` and cached with `@st.cache_resource`.
2. A `ChatPromptTemplate` combines the instructions, the guide text, the chat history and the user's question.
3. The chain `prompt | ChatGoogleGenerativeAI | StrOutputParser` produces a plain-text answer.
4. Messages are stored in `st.session_state` so the conversation survives Streamlit reruns.

## Tech Stack

- [Streamlit](https://streamlit.io/): web UI
- [LangChain](https://python.langchain.com/): prompt and chain handling
- [Google Gemini](https://ai.google.dev/) (`gemini-3.5-flash`): language model
- [pypdf](https://pypi.org/project/pypdf/): PDF text extraction
- python-dotenv: loading the API key from `.env`

## Project Structure

```
Customer-Support-RAG/
├── app.py                      # Streamlit application
├── customer_support_guide.pdf  # Knowledge base (your support guide)
├── requirements.txt            # Python dependencies
├── .env                        # Your API key (not committed to git)
└── README.md
```

## Getting Started

### 1. Clone or download the project

```bash
git clone <your-repo-url>
cd Customer-Support-RAG
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

`requirements.txt`:

```
streamlit
python-dotenv
langchain-core
langchain-google-genai
langchain-community
pypdf
```

### 4. Add your Google API key

Create a file named `.env` in the project folder:

```
GOOGLE_API_KEY=your_google_api_key_here
```

You can get a key from [Google AI Studio](https://aistudio.google.com/apikey).

### 5. Add your support guide

Place your PDF in the project folder as `customer_support_guide.pdf` (next to `app.py`). The app builds its path from the location of `app.py`:

```python
PDF_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "customer_support_guide.pdf")
```

### 6. Run the app

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`.

## Configuration

| What to change | Where in `app.py` |
| --- | --- |
| Gemini model | `ChatGoogleGenerativeAI(model="gemini-2.5-flash", ...)` |
| Bot behaviour, tone, answer length | The system message in `qa_prompt` |
| Greeting message | The `GREETING` constant |
| How many past messages are remembered | `messages[1:][-10:]` in `to_langchain_history` |
| PDF location | `PDF_PATH` |

## Troubleshooting

**`SyntaxError: (unicode error) 'unicodeescape' codec can't decode bytes...`**
A Windows path with backslashes was written in a normal string. Use the `os.path` approach above, a raw string (`r"C:\..."`), or forward slashes.

**"Could not load the support guide"**
The PDF is missing or has a different name or location. Check that `customer_support_guide.pdf` is next to `app.py`.

**The bot always says it doesn't know**
The PDF may be a scanned image with no selectable text. Temporarily add `st.write(len(guide_text))` after loading. If it prints `0`, run OCR on the PDF first.

**Quota or rate limit errors**
You have hit the free-tier limits of the Gemini API. Wait a minute and try again, or use a lighter model.

**`GOOGLE_API_KEY` not found**
Make sure `.env` is in the same folder you run `streamlit run` from and contains the key with no quotes or extra spaces.

## Limitations

- The whole PDF is sent with every question. This works well for small guides but gets slower and more expensive as the document grows (roughly beyond 100 pages).
- Only text is read from the PDF. Images, charts and scanned pages are ignored.
- Chat history lives in the browser session and is lost when the page is refreshed.

## Future Improvements

- Switch to a vector store (e.g. `InMemoryVectorStore` or FAISS) with Google embeddings for larger knowledge bases
- Support multiple PDFs or a file upload in the UI
- Show which part of the guide an answer came from
- Add feedback buttons (👍 / 👎) to track answer quality

## Notes

Never commit your `.env` file. Add this to `.gitignore`:

```
.env
venv/
__pycache__/
```
