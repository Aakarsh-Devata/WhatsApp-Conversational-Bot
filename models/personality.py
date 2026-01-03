import ollama
import json
import yaml

with open("config/settings.yaml", "r") as f:
    config = yaml.safe_load(f)

class PersonalityExtractor:
    def __init__(self):
        self.model = config['llm_model']
        self.system_prompt = "You are an expert linguist and psychologist specialized in analyzing communication patterns."

    def extract_profile(self, messages: list, user_name: str) -> dict:
        """
        Extracts personality profile from a list of messages.
        """
        # Load prompt template
        with open("prompts/personality.txt", "r") as f:
            template = f.read()

        # Format messages for the prompt
        # Take a random sample or last N messages if list is too long
        # For better results, random sample across time is good.
        sample_msgs = messages[:50] if len(messages) > 50 else messages
        formatted_msgs = "\n".join([f"- {m}" for m in sample_msgs])
        
        prompt = template.format(user_name=user_name, messages=formatted_msgs)

        response = ollama.chat(model=self.model, messages=[
            {'role': 'system', 'content': self.system_prompt},
            {'role': 'user', 'content': prompt}
        ])
        
        content = response['message']['content']
        
        # Clean up JSON if LLM adds markdown blocks
        content = content.replace("```json", "").replace("```", "").strip()
        
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            print("Failed to decode JSON from LLM response. content:", content)
            return {"raw_analysis": content}
