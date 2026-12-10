
class _Node:
    __slots__ = ("data", "next")

    def __init__(self, data):
        self.data = data
        self.next = None

#LINKED LIST
class LinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def __len__(self):
        return self._size
    
#INSERT
    def insert(self, data):
        node = _Node(data)
        if self.head is None:
            self.head = node
            self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self._size += 1
        return node

 #DELETE
    def delete(self, predicate):
        prev = None
        current = self.head

        while current is not None:
            if predicate(current.data):
                if prev is None:
                    self.head = current.next
                else:
                    prev.next = current.next
                if current is self.tail:
                    self.tail = prev
                self._size -= 1
                return current.data
            prev = current
            current = current.next

        return None

  #TRAVERSE
    def traverse(self):
        out = []
        current = self.head
        while current is not None:
            out.append(current.data)
            current = current.next
        return out
