from smolagents import CodeAgent, PythonInterpreterTool, ChatMessage, Model
from transformers import pipeline, AutoModelForCausalLM, AutoTokenizer
import torch

class LocalHFModel(Model):
    """
    Hugging Face open-source model wrapper for smolagents.
    """

    def __init__(
        self,
        model_name="microsoft/Phi-3-mini-4k-instruct",
        device=None,
        load_in_4bit=False,
        device_map="auto",
        llm_int8_enable_fp32_cpu_offload=False,
        max_memory=None
    ):
        super().__init__(model_id=model_name)
        self.model_name = model_name
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")

        print(f"🔹 Loading {model_name} on {self.device} ...")
        if load_in_4bit:
            model = AutoModelForCausalLM.from_pretrained(
                model_name,
                device_map=device_map,
                torch_dtype=torch.bfloat16,
                load_in_4bit=True,
                llm_int8_enable_fp32_cpu_offload=llm_int8_enable_fp32_cpu_offload,
                max_memory=max_memory
            )
            tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.pipe = pipeline(
                "text-generation",
                model=model,
                tokenizer=tokenizer,
                max_new_tokens=2048,
                temperature=0.2,
                truncation=True
            )
        else:
            self.pipe = pipeline(
                "text-generation",
                model=model_name,
                torch_dtype=torch.bfloat16,
                device_map=device_map,
                max_new_tokens=2048,
                temperature=0.2,
                truncation=True
            )
        torch.cuda.empty_cache()

    def generate(self, messages, **kwargs) -> ChatMessage:
        user_prompt = ""
        for m in messages:
            if getattr(m, "role", "") == "user":
                user_prompt += f"\n{m.content}"
        prompt = f"### Instruction:\n{user_prompt.strip()}\n\n### Response:\n"

        response = self.pipe(prompt, max_new_tokens=2048)[0]["generated_text"]
        if "### Response:" in response:
            response = response.split("### Response:")[-1].strip()
        return ChatMessage(role="assistant", content=response)
