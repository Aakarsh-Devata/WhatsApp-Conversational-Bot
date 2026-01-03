import ollama
import yaml

with open("config/settings.yaml", "r") as f:
    config = yaml.safe_load(f)

class ResponseGenerator:
    def __init__(self):
        self.model = config['llm_model']

    def generate_reply(self, contact_name: str, incoming_message: str, profile: dict, context_messages: list):
        with open("prompts/response.txt", "r") as f:
            template = f.read()

        # Format context
        # context_messages is list of (text, meta) or just text
        # Let's assume it's list of strings 'Sender: Message'
        context_str = "\n".join([f"- {m[0]}" for m in context_messages])
        
        style = profile.get('style', {})
        
        prompt = template.format(
            contact_name=contact_name,
            tone=style.get('tone', 'neutral'),
            avg_length=style.get('avg_length', 'short'),
            emoji_usage=style.get('emoji_usage', 'moderate'),
            humor=style.get('humor', 'none'),
            keywords=style.get('keywords', []),
            context_messages=context_str,
            incoming_message=incoming_message
        )

        response = ollama.chat(model=self.model, messages=[
            {'role': 'user', 'content': prompt}
        ])
        
        return response['message']['content']
