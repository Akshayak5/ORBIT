
class _TreeNode:
    __slots__ = ("key", "data", "left", "right")

    def __init__(self, key, data):
        self.key = key
        self.data = data
        self.left = None
        self.right = None

#BST
class BST:
    def __init__(self):
        self.root = None

    @classmethod
    def build_from(cls, records, key_fn):
        """Build a BST from a list of records, keyed by key_fn(record)."""
        tree = cls()
        for record in records:
            tree.insert(key_fn(record), record)
        return tree

 
    def insert(self, key, data):
        def _insert(node, key, data):
            if node is None:
                return _TreeNode(key, data)
            if key < node.key:
                node.left = _insert(node.left, key, data)
            elif key > node.key:
                node.right = _insert(node.right, key, data)
            else:
                # Duplicate key — overwrite the stored record.
                node.data = data
            return node

        self.root = _insert(self.root, key, data)

  
    def search(self, key):
        """O(log n) average lookup by key. Returns the stored record
        or None."""
        node = self.root
        while node is not None:
            if key == node.key:
                return node.data
            node = node.left if key < node.key else node.right
        return None

 #INORDER
    def inorder(self):
        out = []

        def _walk(node):
            if node is None:
                return
            _walk(node.left)
            out.append(node.data)
            _walk(node.right)

        _walk(self.root)
        return out
    
#PREORDER
    def preorder(self):
        out = []

        def _walk(node):
            if node is None:
                return
            out.append(node.data)
            _walk(node.left)
            _walk(node.right)

        _walk(self.root)
        return out
    
#POSTORDER
    def postorder(self):
        out = []

        def _walk(node):
            if node is None:
                return
            _walk(node.left)
            _walk(node.right)
            out.append(node.data)

        _walk(self.root)
        return out
