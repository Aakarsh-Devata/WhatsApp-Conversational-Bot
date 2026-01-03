import argparse
import sys
import os
from pipeline.ingest import ingest_chat
from pipeline.index import VectorStore
from pipeline.analyze import analyze_chat
from pipeline.reply import generate_response

def main():
    parser = argparse.ArgumentParser(description="WhatsApp RAG Personality Agent")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Ingest Command
    ingest_parser = subparsers.add_parser("ingest", help="Parse and ingest a WhatsApp chat export")
    ingest_parser.add_argument("--file", required=True, help="Path to _chat.txt file")
    ingest_parser.add_argument("--out", default="data/parsed_chats", help="Output directory for parsed JSON")

    # Index Command (can be separate or part of ingest)
    index_parser = subparsers.add_parser("index", help="Index parsed chat into ChromaDB")
    index_parser.add_argument("--file", required=True, help="Path to parsed .json file")

    # Analyze Command
    analyze_parser = subparsers.add_parser("analyze", help="Extract personality profile")
    analyze_parser.add_argument("--file", required=True, help="Path to parsed .json file")
    analyze_parser.add_argument("--user", required=True, help="Your name in the chat (to learn FROM)")

    # Reply Command
    reply_parser = subparsers.add_parser("reply", help="Generate a reply")
    reply_parser.add_argument("--contact", required=True, help="Name of the contact (used for retrieval)")
    reply_parser.add_argument("--message", required=True, help="The incoming message")

    args = parser.parse_args()

    if args.command == "ingest":
        print(f"Ingesting {args.file}...")
        ingest_chat(args.file, args.out)

    elif args.command == "index":
        print(f"Indexing {args.file}...")
        indexer = VectorStore()
        indexer.index_chat(args.file)

    elif args.command == "analyze":
        print(f"Analyzing {args.file} for user {args.user}...")
        analyze_chat(args.file, args.user)
        
    elif args.command == "reply":
        print(f"Generating reply for {args.contact}...")
        generate_response(args.contact, args.message)
        
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
