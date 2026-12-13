# Ask My Study Notes

A small LangChain learning project: search your own `.md` and `.txt` notes, inspect matching source passages, and optionally ask an AI model to answer using those passages.

The default mode is fully local and needs **no API key**. It uses deterministic token-count vectors, so it finds matching words rather than true semantic synonyms. Optional AI answer generation needs an OpenAI API key and model name. This distinction is intentional and explained below.

## Run on Windows

Open PowerShell in this folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open <http://127.0.0.1:5000> in your browser. Try **“What does a virtual environment do?”** and select **Show matching passages**. Press `Ctrl+C` in PowerShell to stop the server. If port 5000 is already used by your Task Tracker, stop that server first.

Add your own `.md` or `.txt` files under `notes/`, then restart the server to rebuild the in-memory index. The `notes/private/` folder is excluded from indexing and Git. Do not put confidential notes or API keys in a public repository.

For beginner steps, read `RUN_GUIDE.docx`. For a code-to-documentation map, read `HOW_IT_WORKS_AND_DOCS_MAP.docx`.

## Optional AI-generated answers

The app's **Generate an answer** mode is optional. To enable it, install the integration package and set environment variables in the same PowerShell window before starting the server:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-llm.txt
$env:OPENAI_API_KEY = "your-real-api-key"
$env:OPENAI_MODEL = "a-model-name-available-to-your-account"
.\.venv\Scripts\python.exe app.py
```

Get a model name and API key from your provider's current documentation. API use may incur charges. Never save a real key in `.env.example`, code, a screenshot, or Git. The model receives the question and retrieved note passages; it may still make mistakes, so verify its answer against the displayed sources.

## How it works

```text
notes/*.md or *.txt
    -> Document(page_content, source metadata)
    -> RecursiveCharacterTextSplitter
    -> TokenEmbeddings (local word-count vectors)
    -> InMemoryVectorStore

user question -> search_with_score -> matching passages + source names
                                      -> optional prompt -> ChatOpenAI -> answer
```

`TokenEmbeddings` is a custom implementation of LangChain's `Embeddings` interface. It hashes word counts into a vector and runs entirely offline. It **does not understand semantic similarity**: “automobile” may fail to match a note that only says “car.” A production version could replace it with a real embedding model; the rest of the LangChain vector-store interface can remain similar.

The index lives in memory and is rebuilt when the server starts. This keeps setup simple, but means large note collections and frequent updates would need persistent storage and a refresh strategy. The generated answer is constrained by a prompt, but a prompt alone cannot guarantee factual correctness.

## Project files

| Path | Job |
| --- | --- |
| `app.py` | Flask web entry point and form handling |
| `note_assistant.py` | Note loading, chunking, search, optional model call |
| `notes/` | Sample note files that you can edit or replace |
| `templates/index.html` | Browser page |
| `static/style.css` | Browser styling |
| `tests/` | Search, source, chunking, and web checks |
| `requirements.txt` | Packages for local search |
| `requirements-llm.txt` | Optional model integration package |
| `.env.example` | Example variable names, without real credentials |

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The tests need no API key and do not call a hosted model.

## Documentation map

- [LangChain semantic search tutorial](https://docs.langchain.com/oss/python/langchain/knowledge-base): `Document`, chunks, embeddings, vector store, retriever concepts.
- [Recursive text splitter](https://docs.langchain.com/oss/python/integrations/splitters/recursive_text_splitter): `chunk_size`, `chunk_overlap`, `split_documents`.
- [InMemoryVectorStore reference](https://reference.langchain.com/python/langchain-core/vectorstores/in_memory/InMemoryVectorStore): adding documents and searching with scores.
- [Embeddings interface](https://reference.langchain.com/python/langchain-core/embeddings/embeddings/Embeddings): custom `embed_documents` and `embed_query` methods.
- [ChatPromptTemplate reference](https://reference.langchain.com/python/langchain-core/prompts/chat/ChatPromptTemplate): formatting the optional model prompt.
- [ChatOpenAI integration](https://docs.langchain.com/oss/python/integrations/chat/openai): provider package and credentials.

## How to present it in an interview

> “I built a study-note search app using LangChain's Document, text-splitting, embedding, and vector-store interfaces. I used a local token-based embedding for a reproducible no-key demo and made AI answer generation optional. Results display their source file, and tests cover retrieval, no-match cases, chunking, and the web form. I can explain the difference between lexical matching and semantic embeddings and how I would upgrade the index for larger collections.”

Be honest about which parts you built or modified yourself. A good next step is to add one feature independently, such as filtering results by note file or switching to a real embedding provider, then explain the choice and its test.
