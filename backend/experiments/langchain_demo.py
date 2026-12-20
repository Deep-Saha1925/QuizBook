from langchain_core.vectorstores import InMemoryVectorStore
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.services.chunking_service.chunker import chunk_text

TEXT = """A binary tree is a hierarchical data structure in which each node has at most two children, called the left child and the right child. The topmost node is called the root.

Tree traversal means visiting every node exactly once. There are three depth-first traversals: inorder, preorder and postorder. In inorder traversal, we visit the left subtree, then the node, then the right subtree.

A binary search tree is a binary tree with an ordering rule. Every value in the left subtree is smaller than the node, and every value in the right subtree is larger. This makes searching fast, taking O(log n) time on a balanced tree.

A tree is balanced when the heights of the left and right subtrees of every node differ by at most one. AVL trees and red-black trees keep themselves balanced automatically."""

QUERY = "How do you visit nodes in inorder?"

# 1) CHUNKING: ours vs LangChain's
ours = chunk_text(TEXT, chunk_size=300, overlap=60)
splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=60)
theirs = splitter.split_text(TEXT)
print(f"Our chunker: {len(ours)} chunks | LangChain: {len(theirs)} chunks\n")
for i, c in enumerate(theirs):
    print(f"[LangChain {i}] {c[:70]!r}...")

# 2) EMBEDDINGS + 3) SEARCH: LangChain wrappers around the SAME model we use
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    encode_kwargs={"normalize_embeddings": True},
)
store = InMemoryVectorStore.from_texts(theirs, embedding=embeddings)

print(f"\nQuery: {QUERY}")
for doc, score in store.similarity_search_with_score(QUERY, k=2):
    print(f"  score={score:.3f} | {doc.page_content[:80]!r}")