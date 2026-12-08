# 📚 ASTU Study Companion

Chat with your own notes and PDFs. A RAG app built with LlamaIndex, Gemini, and Streamlit.

## Features

- ChatGPT-style chat with memory of earlier questions
- Upload PDF, TXT, and MD files from the UI
- Delete documents, start a new chat, and save the chat as a file
- Streaming answers with sources shown under each reply
- Grounded answers: it says so when the documents don't cover the question
- Model and temperature settings

## How it works

Documents are split into chunks, turned into embeddings, and stored in a local vector index. Each question retrieves the most relevant chunks, and Gemini answers using only those chunks.

## Run it

1. `python -m venv .venv`, then activate it
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your Google API key
4. `streamlit run app.py`
5. Upload documents from the sidebar and start chatting

Indexing is slow on the Gemini free tier (rate limits), so large PDFs can take several minutes.

## Tech

Python, LlamaIndex, Google Gemini (LLM + embeddings), Streamlit
