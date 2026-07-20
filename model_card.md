# DocuBot Model Card

This model card is a short reflection on your DocuBot system. Fill it out after you have implemented retrieval and experimented with all three modes:

1. Naive LLM over full docs  
2. Retrieval only  
3. RAG (retrieval plus LLM)

Use clear, honest descriptions. It is fine if your system is imperfect.

---

## 1. System Overview

**What is DocuBot trying to do?**  
DocuBot is trying to retrieve information using different methods to answer specific questions.

**What inputs does DocuBot take?**  
It takes user inputs and looks for the documents in the folders to answer the questions.

**What outputs does DocuBot produce?**
Depending on the mode selected, DocuBot produces different outputs: it provides natural language answers using the LLM's internal knowledge in Naive mode, displays raw, relevant text snippets from your documentation in Retrieval-only mode, or synthesizes those snippets into a coherent, natural language answer in RAG mode.

---

## 2. Retrieval Design

**How does your retrieval system work?**  
To find answers, the system breaks the documents into small, manageable pieces. It then finds the best matches by counting how many words from your question appear in each piece. Finally, it sorts these pieces by their match score and returns the most relevant ones.

**What tradeoffs did you make?**  
I chose a simple word-counting method instead of a complex AI-based search. This makes the system very fast and easy to build, but it is less precise than a more advanced system that understands the meaning behind the words.

## 3. Use of the LLM (Gemini)

**When does DocuBot call the LLM and when does it not?**  
Briefly describe how each mode behaves.

- Naive LLM mode: The system calls the LLM immediately to answer based on its own training, without looking at your documents.

- Retrieval only mode: The system does not call the LLM; it simply finds and displays the most relevant document pieces for you.

- RAG mode: The system first retrieves relevant pieces from your documents, then calls the LLM to write a natural language answer using only that provided information.


**What instructions do you give the LLM to keep it grounded?**  
The system instructs the LLM to base its entire answer exclusively on the provided document snippets. If the information is not present, it must state "I do not know" to avoid guessing. Furthermore, the LLM is required to explicitly cite the filename of the source document for every answer it provides.


## 4. Experiments and Comparisons

Run the **same set of queries** in all three modes. Fill in the table with short notes.

You can reuse or adapt the queries from `dataset.py`.

| Query | Naive LLM: helpful or harmful? | Retrieval only: helpful or harmful? | RAG: helpful or harmful? | Notes |
|------|---------------------------------|--------------------------------------|---------------------------|-------|

- Where is the auth token generated? Harmful | Helpful | Helpful | RAG cites source correctly.
- How do I connect to the database? Helpful | Helpful | Helpful | All modes work here.
- Which endpoint lists all users? Harmful | Helpful |Helpful | Naive mode hallucinates.
- How does a client refresh an access token? Harmful | Helpful | Helpful | RAG is best for clarity.


**What patterns did you notice?**  

- When does naive LLM look impressive but untrustworthy?  
It looks impressive when it provides a confident, well-structured answer, but it is untrustworthy because it often hallucinates facts that aren't in the documentation.

- When is retrieval only clearly better?
It is clearly better when you need to see the exact, raw evidence from the documents to verify information yourself without any LLM interpretation.

- When is RAG clearly better than both?
RAG is clearly better when you want a concise, natural language answer that is grounded in the provided documents and includes citations for verification.


## 5. Failure Cases and Guardrails

**Describe at least two concrete failure cases you observed.**  
For each one, say:

- What was the question?  
- What did the system do?  
- What should have happened instead?

> _Failure case 1 here._
When asked "How do I bake a chocolate cake?" in Naive LLM mode, the system confidently hallucinated a recipe even though that information is not in the documentation. Instead, it should have stated that the requested information was not available. 

> _Failure case 2 here._

When asked a technical question about an endpoint that does not exist in the documentation, Naive LLM mode guessed at a response. Instead, it should have identified that the answer was missing and refused to provide information.

**When should DocuBot say “I do not know based on the docs I have”?**  
Give at least two specific situations.

The system should use this response whenever the retrieval step returns no relevant snippets from the documentation. It should also use this response if the retrieved snippets are completely unrelated to the user's query, ensuring the bot does not provide irrelevant or misleading information.

**What guardrails did you implement?** 

I implemented a search-level guardrail in the retrieve method to filter out low-confidence results and an explicit response-level guardrail in answer_rag. These ensure that if no relevant information is found, the system safely refuses to answer instead of hallucinating.

## 6. Limitations and Future Improvements

**Current limitations**  
List at least three limitations of your DocuBot system.

1. _Limitation 1_

Limited Understanding: The system uses simple word-matching, so it lacks a deep, semantic understanding of complex or multi-step questions.

2. _Limitation 2_

Scope Restricted: It can only answer questions based on the specific documents provided; it cannot learn or adapt to new information on its own.

3. _Limitation 3_

No Context Retention: The bot treats each question as a new interaction and does not remember previous parts of a conversation.

**Future improvements**  
List two or three changes that would most improve reliability or usefulness.

1. _Improvement 1_

Add Semantic Search: Incorporate vector embeddings to allow the system to understand the meaning behind questions, not just keywords.


2. _Improvement 2_

Add Conversation Memory: Enable the system to remember previous questions and answers so it can handle follow-up queries.

3. _Improvement 3_

Automate Indexing: Build a pipeline that automatically updates the index whenever a source document is modified or added.

## 7. Responsible Use

**Where could this system cause real world harm if used carelessly?**  

If used carelessly, the system could cause real-world harm by providing incorrect or outdated technical instructions, leading users to misconfigure systems or compromise security. Furthermore, if users over-trust the LLM's output and fail to verify it against the actual documentation, they might confidently act on hallucinated information that could result in data loss or system downtime.


**What instructions would you give real developers who want to use DocuBot safely?**  

- _Guideline 1_

Always verify critical or complex technical instructions against the original source documentation before applying them to a live system.

- _Guideline 2_

Treat the LLM's answers as helpful suggestions rather than absolute truth, especially when the bot indicates it is unsure.

- _Guideline 3 (optional)_

Prioritize using the Retrieval-only or RAG modes, which allow you to review the original document snippets alongside the bot's summary.

---
