from smolagents import ChatMessage, Model
import google.generativeai as genai

class GeminiModel(Model):
    """
    Wrapper for Gemini Flash to work with smolagents (expects .generate()).
    """

    def __init__(self, model_name="gemini-2.5-flash", api_key=None, **kwargs):
        super().__init__(model_id=model_name, **kwargs)
        if api_key:
            genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)

    def generate(self, messages, **kwargs) -> ChatMessage:
        """
        smolagents passes messages as list[dict] | list[ChatMessage]
        We'll flatten both types into a single text prompt.
        """
        prompt_parts = []

        for m in messages:
            # Handle dict message
            if isinstance(m, dict):
                role = m.get("role", "user")
                content = m.get("content", "")
            # Handle ChatMessage
            elif isinstance(m, ChatMessage):
                role = getattr(m, "role", "assistant")
                content = getattr(m, "content", "")
            else:
                continue  # skip unsupported types

            # Flatten list content (e.g. [{"text": "hello"}])
            if isinstance(content, list):
                text_parts = []
                for c in content:
                    if isinstance(c, dict) and "text" in c:
                        text_parts.append(c["text"])
                    else:
                        text_parts.append(str(c))
                content = "\n".join(text_parts)

            prompt_parts.append(f"{role}: {content}")

        # Combine all messages into one prompt
        prompt = "\n".join(prompt_parts)

        # Call Gemini API
        response = self.model.generate_content(prompt)

        # Wrap in ChatMessage (smolagents expects this)
        return ChatMessage(role="assistant", content=response.text)
