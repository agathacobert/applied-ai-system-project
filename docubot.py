"""
Core DocuBot class responsible for:
- Loading documents from the docs/ folder
- Building a simple retrieval index (Phase 1)
- Retrieving relevant snippets (Phase 1)
- Supporting retrieval only answers
- Supporting RAG answers when paired with Gemini (Phase 2)
"""

from fileinput import filename
import os
import glob
from pydoc import text
import re

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "to", "of", "in", "on",
    "for", "and", "or", "do", "does", "did", "how", "what", "which", "where",
    "when", "who", "why", "i", "you", "it", "this", "that", "these", "those",
    "there", "any", "mention", "me", "my", "can", "with", "from", "into", "as",
    "docs", "doc", "documentation",
}

def _tokenize(text):
        return re.findall(r"[a-z0-9]+", text.lower())

class DocuBot:
    def __init__(self, docs_folder="docs", llm_client=None):
        self.docs_folder = docs_folder
        self.llm_client = llm_client

        # 2. Use 'self.' to call methods defined inside this class
        self.documents = self.load_documents()
        self.chunks = self._build_chunks(self.documents)

    # -----------------------------------------------------------
    # Document Loading
    # -----------------------------------------------------------

    def load_documents(self):
        docs = []
        # Explicitly targets all markdown files in the 'docs' folder
        pattern = os.path.join("docs", "*.md")
        for path in glob.glob(pattern):
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()
                filename = os.path.basename(path)
                docs.append((filename, text))
        return docs



    # -----------------------------------------------------------
    # Index Construction (Phase 1)
    # -----------------------------------------------------------

    def build_index(self, documents):

        index = {}
        for filename, text in documents:
            words = text.lower().split()
            for word in words:
                word = word.strip('.,!?;:"\'')
                if word:
                    if word not in index:
                        index[word] = []
                    if filename not in index[word]:
                        index[word].append(filename)
        return index
    
    # -----------------------------------------------------------
    # Chunking (Phase 3)
    # -----------------------------------------------------------

    def _build_chunks(self, documents):
        """
        Split each document into paragraph-sized chunks (separated by blank
        lines).
        """
        chunks = []
        for filename, text in documents:
            paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text)]
            for paragraph in paragraphs:
                if paragraph:
                    chunks.append((filename, paragraph))
        return chunks


    # -----------------------------------------------------------
    # Scoring and Retrieval (Phase 1)
    # -----------------------------------------------------------

    def score_document(self,query, text):
        query_words = [w for w in _tokenize(query) if w not in STOPWORDS]
        text_tokens = set(_tokenize(text))
        return sum(1 for word in query_words if word in text_tokens)
            

    def retrieve(self, query, top_k=1):
        MIN_CONFIDENT_SCORE = 1
        scored = []
        for filename, chunk_text in self.chunks:
            score = self.score_document(query, chunk_text)

            if score > 0:
                scored.append((score, filename, chunk_text))
            
        scored.sort(key=lambda item: item[0], reverse=True)
        
        # Guardrail: refuse if the best score is below the threshold
        if not scored or scored[0][0] < MIN_CONFIDENT_SCORE:
            return []
            
        return [(filename, chunk_text) for score, filename, chunk_text in scored[:top_k]]

    # -----------------------------------------------------------
    # Answering Modes
    # -----------------------------------------------------------

    def answer_retrieval_only(self, query, top_k=3):
        """
        Phase 1 retrieval only mode.
        Returns raw snippets and filenames with no LLM involved.
        """
        snippets = self.retrieve(query, top_k=top_k)

        if not snippets:
            return "I do not know based on these docs."

        formatted = []
        for filename, text in snippets:
            formatted.append(f"[{filename}]\n{text}\n")

        return "\n---\n".join(formatted)

    def answer_rag(self, query, top_k=3):
        """
        Phase 2 RAG mode.
        Uses student retrieval to select snippets, then asks Gemini
        to generate an answer using only those snippets.
        """
        if self.llm_client is None:
            raise RuntimeError(
                "RAG mode requires an LLM client. Provide a GeminiClient instance."
            )

        snippets = self.retrieve(query, top_k=top_k)

        if not snippets:
            return "I could not find the answers based on these docs. Please try rephrasing your question or checking a different section"

        return self.llm_client.answer_from_snippets(query, snippets)

    # -----------------------------------------------------------
    # Bonus Helper: concatenated docs for naive generation mode
    # -----------------------------------------------------------

    def full_corpus_text(self):
        """
        Returns all documents concatenated into a single string.
        This is used in Phase 0 for naive 'generation only' baselines.
        """
        return "\n\n".join(text for _, text in self.documents)
