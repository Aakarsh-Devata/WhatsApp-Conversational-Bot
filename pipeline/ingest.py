import re
import json
import os
from datetime import datetime
from typing import List, Dict, Optional

class WhatsAppParser:
    def __init__(self):
        # Regex patterns for WhatsApp chat formats
        # Format 1: [02/01/24, 12:34:56] Sender: Message
        self.pattern_bracket = re.compile(r'^\[(\d{2}/\d{2}/\d{2,4},? \d{1,2}:\d{2}:?\d{0,2}\s?[AP]?M?)\] (.*?): (.*)', re.DOTALL)
        
        # Format 2: 02/01/24, 12:34 - Sender: Message (Android/older iOS)
        self.pattern_dash = re.compile(r'^(\d{2}/\d{2}/\d{2,4},? \d{1,2}:\d{2}\s?[AP]?M?) - (.*?): (.*)', re.DOTALL)

    def parse_file(self, file_path: str, user_name: str = "You") -> List[Dict]:
        """
        Parses a WhatsApp chat export file.
        
        Args:
            file_path: Path to the .txt file
            user_name: The name used to identify the user (for 'sent' messages)
            
        Returns:
            List of message dictionaries
        """
        messages = []
        current_date = None
        
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            match = self._match_line(line)
            
            if match:
                timestamp_str, sender, text = match
                
                # Basic cleaning
                if text == "<Media omitted>" or text == "This message was deleted":
                    continue
                    
                msg = {
                    "timestamp": timestamp_str,
                    "sender": sender,
                    "text": text,
                    "is_reply": False  # Logic for this is complex, defaulting to False for now
                }
                messages.append(msg)
            else:
                # Continuation of previous message (newline in message)
                if messages:
                    messages[-1]['text'] += "\n" + line
                    
        return messages

    def _match_line(self, line):
        # Try bracket format
        match = self.pattern_bracket.match(line)
        if match:
            return match.groups()
            
        # Try dash format
        match = self.pattern_dash.match(line)
        if match:
            return match.groups()
            
        return None

def ingest_chat(file_path: str, output_dir: str):
    """
    Ingests a chat file and saves it as JSON.
    """
    parser = WhatsAppParser()
    messages = parser.parse_file(file_path)
    
    if not messages:
        print(f"No messages parsed from {file_path}")
        return

    # Infer contact name from the other person in the chat
    senders = set(m['sender'] for m in messages)
    # This is a bit heuristic; we assume the file is named "WhatsApp Chat with Contact.txt" usually
    # Or we just use the filename
    base_name = os.path.basename(file_path).replace(".txt", "").replace("WhatsApp Chat with ", "")
    
    output_file = os.path.join(output_dir, f"{base_name}.json")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(messages, f, indent=2, ensure_ascii=False)
    
    print(f"Saved {len(messages)} messages to {output_file}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2:
        ingest_chat(sys.argv[1], sys.argv[2])
    else:
        print("Usage: python ingest.py <input_file> <output_dir>")
