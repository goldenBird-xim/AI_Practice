"""Load local notes, retrieve matching passages, and optionally call an LLM."""

import hashlib
import os
import re
from dataclasses import dataclass
from pathlib import Path

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter


STOP_WORDS = {
    "a", "about", "an", "and", "are", "can", "do", "does", "for", "from",
    "how", "i", "in", "is", "it", "my", "of", "on", "or", "the", "this",
    "to", "what", "when", "where", "which", "why", "with",
}


def words(text):
    """Return useful lowercase words for simple local search."""
    return [word for word in re.findall(r"[a-z0-9_]+", text.lower()) if word not in STOP_WORDS]


class TokenEmbeddings(Embeddings):
    """Local token-count vectors: fast and key-free, but not semantic embeddings."""

    def __init__(self, dimensions=512):
        self.dimensions = dimensions

    def _embed(self, text):
        vector = [0.0] * self.dimensions
        for word in words(text):
            digest = hashlib.blake2b(word.encode("utf-8"), digest_size=8).digest()
            position = int.from_bytes(digest, "big") % self.dimensions
            vector[position] += 1.0
        return vector

    def embed_documents(self, texts):
        return [self._embed(text) for text in texts]

    def embed_query(self, text):
        return self._embed(text)


@dataclass(frozen=True)
class SearchHit:
    source: str
    passage: str
    score: float


class NoteAssistant:
    def __init__(self, notes_dir):
        self.notes_dir = Path(notes_dir)
        self.source_count = 0
        self.chunk_count = 0
        self.vector_store = None
        self.reload()

    def reload(self):
        """Read .md/.txt files, split them, and build a small in-memory index."""
        documents = []
        if self.notes_dir.exists():
            paths = sorted(
                path for path in self.notes_dir.rglob("*")
                if path.is_file()
                and path.suffix.lower() in {".md", ".txt"}
                and "private" not in path.relative_to(self.notes_dir).parts
            )
            for path in paths:
                content = path.read_text(encoding="utf-8").strip()
                if content:
                    documents.append(
                        Document(
                            page_content=content,
                            metadata={"source": path.relative_to(self.notes_dir).as_posix()},
                        )
                    )

        self.source_count = len(documents)
        splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=60)
        chunks = splitter.split_documents(documents)
        self.chunk_count = len(chunks)
        self.vector_store = None
        if chunks:
            self.vector_store = InMemoryVectorStore(TokenEmbeddings())
            self.vector_store.add_documents(chunks)

    def search(self, question, limit=3):
        """Return passages sharing terms with the question, highest score first."""
        query_words = set(words(question))
        if not query_words or self.vector_store is None:
            return []
        matches = self.vector_store.similarity_search_with_score(
            question, k=min(max(limit * 3, 1), self.chunk_count)
        )
        hits = []
        for document, score in matches:
            if score <= 0 or not query_words.intersection(words(document.page_content)):
                continue
            hits.append(
                SearchHit(
                    source=document.metadata["source"],
                    passage=document.page_content,
                    score=round(float(score), 3),
                )
            )
            if len(hits) == limit:
                break
        return hits

    def generate_answer(self, question, hits):
        """Use a provider model only when credentials and a model name are set."""
        if not hits:
            return "I could not find relevant passages in these notes."
        if not os.getenv("OPENAI_API_KEY") or not os.getenv("OPENAI_MODEL"):
            raise RuntimeError("Set OPENAI_API_KEY and OPENAI_MODEL to enable AI answers.")

        try:
            from langchain_openai import ChatOpenAI
        except ImportError as exc:
            raise RuntimeError("Install requirements-llm.txt to enable AI answers.") from exc

        context = "\n\n".join(
            f"Source: {hit.source}\nPassage: {hit.passage}" for hit in hits
        )
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "Answer using only the supplied passages. If they do not contain "
                    "the answer, say 'I cannot find that in these notes.' "
                    "Keep the answer short and mention the source file.",
                ),
                ("human", "Question: {question}\n\nPassages:\n{context}"),
            ]
        )
        model = ChatOpenAI(model=os.environ["OPENAI_MODEL"])
        response = model.invoke(prompt.format_messages(question=question, context=context))
        return str(response.content)
