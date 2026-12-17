from app.services.generation_service.llm import generate

SYSTEM = "You answer ONLY from the provided context. If the answer is not in the context, say: Not in the material."
CONTEXT = "A binary search tree keeps smaller values in the left subtree and larger values in the right subtree."

for question in ["Where do smaller values go in a BST?", "Who won the 1998 football World Cup?"]:
    result = generate(SYSTEM, f"Context:\n{CONTEXT}\n\nQuestion: {question}")
    print(f"\nQ: {question}\nA: {result.text.strip()}")
    print(f"tokens: {result.input_tokens} in / {result.output_tokens} out")