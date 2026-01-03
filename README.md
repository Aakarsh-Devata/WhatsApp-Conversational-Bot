# WhatsApp RAG Personality Agent

A local, privacy-focused AI agent that leans your communication style from WhatsApp chat exports and generates personalized replies using open-source LLMs (Ollama + ChromaDB).

## Features
- **Privacy First**: Runs 100% locally. No data leaves your machine.
- **Personality Extraction**: Analyzes your chat history to learn your tone, emoji usage, and humor.
- **RAG Memory**: Retrieves relevant past conversations to provide context-aware responses.
- **Multi-Contact Support**: Maintains separate memory and personality profiles for each contact.

## Prerequisites
- **Python 3.10+**
- **Ollama** installed and running.

### Required Models
Pull the necessary models using Ollama:
```bash
ollama pull mistral
ollama pull nomic-embed-text
```

## Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/Aakarsh-Devata/WhatsApp-Conversational-Bot.git
   cd WhatsApp-Conversational-Bot
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### 1. Ingest Chat Data
Export your WhatsApp chat to a `.txt` file (without media) and place it in `data/raw_chats/`.

```bash
python3 app.py ingest --file "data/raw_chats/your_chat.txt"
```

### 2. Index Memories
Create the vector database for the chat.
```bash
python3 app.py index --file "data/parsed_chats/your_chat.json"
```

### 3. Analyze Personality
Extract your communication style from the chat. Replace `Your Name` with your exact name in the chat log.
```bash
python3 app.py analyze --file "data/parsed_chats/your_chat.json" --user "Your Name"
```

### 4. Generate Reply
Generate a response in your style.
```bash
python3 app.py reply --contact "your_chat" --message "Incoming message here"
```

## Results
Here is an example of the agent mimicking the user **Aakarsh** based on real chat data with **Himakar**.

**User Personality Profile (Extracted):**
- **Tone**: Casual
- **Humor**: Sarcastic, Witty
- **Keywords**: "Ayyooo", "Bhai", "Got it. Done done"
- **Emoji Usage**: Frequent

**Test Scenario:**
- **Incoming Message**: "Hey bro whassup"
- **Agent Reply**:
> "Hey there Bhai, Ayyooo! What's up? 😜 Just chilling at home today. How about you? 😉"

## Project Structure
```
whatsapp-rag-agent/
├── data/               # Stores raw chats, parsed JSON, and profiles
├── embeddings/         # ChromaDB vector store
├── models/             # Logic for Embedding, Personality, Generator, Retriever
├── pipeline/           # Scripts for Ingest, Index, Analyze, Reply
├── prompts/            # LLM Prompts
├── config/             # Configuration settings
└── app.py              # Main CLI entrypoint
```
