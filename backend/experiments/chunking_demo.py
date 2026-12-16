from app.services.chunking_service.chunker import chunk_text

TEXT = """A binary tree is a hierarchical data structure in which each node has at most two children, called the left child and the right child. The topmost node is called the root.

Tree traversal means visiting every node exactly once. There are three depth-first traversals: inorder, preorder and postorder. In inorder traversal, we visit the left subtree, then the node, then the right subtree.

A binary search tree is a binary tree with an ordering rule. Every value in the left subtree is smaller than the node, and every value in the right subtree is larger. This makes searching fast, taking O(log n) time on a balanced tree.

A tree is balanced when the heights of the left and right subtrees of every node differ by at most one. AVL trees and red-black trees keep themselves balanced automatically."""

for size, overlap in [(300, 0), (300, 60)]:
    chunks = chunk_text(TEXT, chunk_size=size, overlap=overlap)
    print(f"\n===== chunk_size={size}, overlap={overlap} -> {len(chunks)} chunks =====")
    for i, c in enumerate(chunks):
        print(f"\n[{i}] ({len(c)} chars)\n{c}")