from transformers import BlenderbotTokenizer, BlenderbotForConditionalGeneration

class AIService:
    def __init__(self):
        print("[AIService] Cargando modelo BlenderBot de Hugging Face...")
        model_name = "facebook/blenderbot-400M-distill"
        
        # El tokenizador prepara el texto para el modelo
        self.tokenizer = BlenderbotTokenizer.from_pretrained(model_name)
        # El modelo genera la respuesta
        self.model = BlenderbotForConditionalGeneration.from_pretrained(model_name)
        
        print("[AIService] Modelo cargado con éxito.")

    def generate_response(self, user_input: str, history=None):
        
        print(f"[AIService] Procesando con BlenderBot: '{user_input}'")

        # Prepara la entrada usando el tokenizador
        inputs = self.tokenizer(user_input, return_tensors="pt")

        # Genera una respuesta a partir de la entrada
        reply_ids = self.model.generate(**inputs)

        # Decodifica la respuesta para que sea texto legible
        response_text = self.tokenizer.batch_decode(reply_ids, skip_special_tokens=True)[0]
        
        return response_text.strip() if response_text else "No pude generar una respuesta.", None