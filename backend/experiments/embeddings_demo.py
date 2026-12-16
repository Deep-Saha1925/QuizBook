from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

sentences = [
    "A binary tree is a data structure where each node has at most two children.",
    "In a binary tree, every node can have up to two child nodes.",
    "The French Revolution began in 1789.",
]

embeddings = model.encode(sentences)

print("Shape:", embeddings.shape)          # (3, 384)
print("First 5 numbers of sentence 1:", embeddings[0][:5])

print("Sim 1 vs 2 (same meaning):", float(util.cos_sim(embeddings[0], embeddings[1])))
print("Sim 1 vs 3 (unrelated):   ", float(util.cos_sim(embeddings[0], embeddings[2])))