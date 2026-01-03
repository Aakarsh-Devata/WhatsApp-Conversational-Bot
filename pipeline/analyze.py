import json
import os
import sys
import yaml
from models.personality import PersonalityExtractor

with open("config/settings.yaml", "r") as f:
    config = yaml.safe_load(f)

def analyze_chat(parsed_chat_path: str, user_name: str = "Aakarsh"):
    """
    Analyzes all 'sent' messages from the parsed chat to build a profile.
    NOTE: user_name here is the name of the person we want to MIMIC (the user).
    """
    with open(parsed_chat_path, 'r', encoding='utf-8') as f:
        messages = json.load(f)
        
    # Filter messages sent by the user we want to mimic
    # But wait, the objective is "Learns your communication style per person".
    # So we need to look at messages sent by "Aakarsh" (me) TO the other person.
    # The user_name arg should be MY name in the chat logs.
    
    my_messages = [m['text'] for m in messages if m['sender'] == user_name]
    
    if not my_messages:
        print(f"No messages found for sender '{user_name}'. Check the sender name in the parsed JSON.")
        return

    print(f"Analyzing {len(my_messages)} messages sent by {user_name}...")
    
    extractor = PersonalityExtractor()
    profile = extractor.extract_profile(my_messages, user_name)
    
    # Save profile
    base_name = os.path.basename(parsed_chat_path).replace(".json", "")
    output_path = os.path.join(config['profiles_dir'], f"{base_name}_profile.json")
    
    final_data = {
        "contact": base_name,
        "style": profile,
        "source_messages_count": len(my_messages)
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(final_data, f, indent=2)
        
    print(f"Profile saved to {output_path}")
    print(json.dumps(final_data, indent=2))

if __name__ == "__main__":
    if len(sys.argv) > 2:
        analyze_chat(sys.argv[1], sys.argv[2])
    else:
        print("Usage: python analyze.py <parsed_chat_json> <my_sender_name>")
