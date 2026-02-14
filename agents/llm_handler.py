from langchain_ollama import ChatOllama


class LLMHandler:
    def __init__(self, provider="ollama"):
        if provider == "ollama":
            self.llm = ChatOllama(model="llama3.1", temperature=0.7)
       
    
    def generate_response(self, prompt):
        response = self.llm.invoke(prompt)
        return response.content
