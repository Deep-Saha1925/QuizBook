from sentence_transformers import CrossEncoder

model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

query = "What does a router do?"
passages = [
    "A router connects different networks and sends data packets towards their destination.",
    "A switch connects devices inside the same local network.",
    "The French Revolution began in 1789.",
]

scores = model.predict([(query, p) for p in passages])
for p, s in sorted(zip(passages, scores), key=lambda x: x[1], reverse=True):
    print(f"{s:7.2f} | {p}")