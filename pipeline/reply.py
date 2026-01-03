import json
import os
import sys
import yaml
from models.retriever import Retriever
from models.generator import ResponseGenerator

with open("config/settings.yaml", "r") as f:
    config = yaml.safe_load(f)

def generate_response(contact_name: str, message: str):
    # 1. Load User Profile
    # Assuming contact_name matches the profile filename prefix
    # Need to find the profile
    # For now, let's assume we pass the exact name used in file generation "WhatsApp Chat with XYZ" -> "XYZ"
    
    # We normalized names in index_chat as just os.path.basename of the file.
    # We should probably list profiles and find the best match or expect exact match.
    # Let's try exact match for V1.
    
    # But wait, index.py used "WhatsApp Chat with Contact.json" -> "WhatsApp Chat with Contact" collection name (sanitized)
    # analyze.py used "WhatsApp Chat with Contact_profile.json"
    
    # Let's try to match loosely
    profile_path = None
    sanitized_contact = "".join(x for x in contact_name if x.isalnum() or x in "_-").lower()
    
    # Look for profile
    for fname in os.listdir(config['profiles_dir']):
        if sanitized_contact in fname.lower() or contact_name.lower() in fname.lower():
             profile_path = os.path.join(config['profiles_dir'], fname)
             break
    
    if not profile_path:
        print(f"No profile found for contact containing '{contact_name}'")
        print("Please run analyze.py first.")
        # Fallback empty profile
        profile = {"style": {}}
    else:
        with open(profile_path, 'r') as f:
            profile = json.load(f)
            
    # 2. Retrieve Context
    retriever = Retriever()
    # Query needs to find the collection. The collection name is sanitized version of the full filename usually.
    # We need to pass the exact collection name. 
    # Let's assume the user passes the unique part of the filename.
    
    # This is a bit tricky without a mapping DB. 
    # Let's assume the 'contact_name' passed here IS the one used for collection.
    relevant_docs = retriever.query(contact_name, message, k=5)
    
    # 3. Generate Reply
    generator = ResponseGenerator()
    reply = generator.generate_reply(contact_name, message, profile, relevant_docs)
    
    print("\n--- Generated Reply ---\n")
    print(reply)
    print("\n-----------------------\n")
    return reply

if __name__ == "__main__":
    if len(sys.argv) > 2:
        generate_response(sys.argv[1], sys.argv[2])
    else:
        print("Usage: python reply.py <contact_name> <message>")
