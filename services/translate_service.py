from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch


class Translator:

    def __init__(self):

        model_name = "Helsinki-NLP/opus-mt-en-ru"

        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

    def translate(self, text):

        inputs = self.tokenizer(
            text,
            return_tensors="pt",
            truncation=True
        )

        output = self.model.generate(
            **inputs,
            max_length=512
        )

        translated = self.tokenizer.decode(
            output[0],
            skip_special_tokens=True
        )

        return translated