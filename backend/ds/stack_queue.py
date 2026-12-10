

class _Node:
    __slots__ = ("data", "next")

    def __init__(self, data):
        self.data = data
        self.next = None

#STACK
class Stack:
    """LIFO — push/pop off the same end (the head)."""

    def __init__(self):
        self._top = None
        self._size = 0

    def __len__(self):
        return self._size

    def push(self, item):
        node = _Node(item)
        node.next = self._top
        self._top = node
        self._size += 1

    def pop(self):
        if self._top is None:
            return None
        node = self._top
        self._top = node.next
        self._size -= 1
        return node.data

    def peek(self):
        return self._top.data if self._top else None

    def is_empty(self):
        return self._top is None

    def to_list(self):
        """Most-recently-pushed first (top of stack first) — that's
        the order the Dashboard's 'Recent activity' feed expects."""
        out = []
        current = self._top
        while current is not None:
            out.append(current.data)
            current = current.next
        return out

#QUEUE
class Queue:
    """FIFO — enqueue at the tail, dequeue from the head."""

    def __init__(self):
        self._head = None
        self._tail = None
        self._size = 0

    def __len__(self):
        return self._size

    def enqueue(self, item):
        node = _Node(item)
        if self._tail is None:
            self._head = node
            self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def dequeue(self):
        if self._head is None:
            return None
        node = self._head
        self._head = node.next
        if self._head is None:
            self._tail = None
        self._size -= 1
        return node.data

    def is_empty(self):
        return self._head is None

    def to_list(self):
        """Front to back — index 0 is next to be dequeued."""
        out = []
        current = self._head
        while current is not None:
            out.append(current.data)
            current = current.next
        return out




_OPERATORS = {"+", "-", "*", "/"}

#POSTFIX EVALUATION
def evaluate_postfix(expression):
    tokens = expression.strip().split()

    if not tokens:
        raise ValueError("Expression is empty")

    stack = Stack()

    for token in tokens:
        if token in _OPERATORS:
            b = stack.pop()
            a = stack.pop()

            if a is None or b is None:
                raise ValueError(
                    f"Not enough operands for '{token}'"
                )

            if token == "+":
                result = a + b
            elif token == "-":
                result = a - b
            elif token == "*":
                result = a * b
            else:  # "/"
                if b == 0:
                    raise ValueError("Division by zero")
                result = a / b

            stack.push(result)
        else:
            try:
                stack.push(float(token))
            except ValueError:
                raise ValueError(f"Unrecognized token: '{token}'")

    if len(stack) != 1:
        raise ValueError(
            "Malformed expression — too many values left on the stack"
        )

    result = stack.pop()


    if isinstance(result, float) and result.is_integer():
        return int(result)
    return result
