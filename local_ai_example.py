from transformers import pipeline

# Load a pre-trained model for text generation
model_name = "gpt2"  # You can also use other models like 'distilgpt2'
generator = pipeline('text-generation', model=model_name)

# Generate text
prompt = "The future of AI is"
output = generator(prompt, max_length=50, num_return_sequences=1)
print(output[0]['generated_text'])