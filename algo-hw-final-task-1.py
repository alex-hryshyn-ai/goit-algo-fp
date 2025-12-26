class Node:
    def __init__(self, data, next=None):
        self.data = data
        self.next = next

    def __repr__(self) -> str:
        return f"Node({self.data!r})"


class LinkedList:
    def __init__(self, iterable=None):
        self.head = None
        if iterable is not None:
            for x in iterable:
                self.append(x)

    def append(self, data) -> None:
        new_node = Node(data)
        if self.head is None:
            self.head = new_node
            return
        cur = self.head
        while cur.next is not None:
            cur = cur.next
        cur.next = new_node

    def to_list(self) -> list:
        out = []
        cur = self.head
        while cur is not None:
            out.append(cur.data)
            cur = cur.next
        return out

    @staticmethod
    def from_head(head) -> "LinkedList":
        ll = LinkedList()
        ll.head = head
        return ll

    def __iter__(self):
        cur = self.head
        while cur is not None:
            yield cur.data
            cur = cur.next

    def __repr__(self) -> str:
        return f"LinkedList({self.to_list()!r})"


def reverse_linked_list(head: Node | None) -> Node | None:
    """
    Реверсує однозв'язний список in-place, змінюючи посилання між вузлами.
    Повертає нову голову списку.
    """
    prev = None
    cur = head
    while cur is not None:
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt
    return prev


def merge_sorted_lists(a: Node | None, b: Node | None) -> Node | None:
    """
    Об'єднує два ВІДСОРТОВАНІ однозв'язні списки у один відсортований.
    Стабільне злиття: якщо a.data == b.data, елемент береться з `a` першим.
    """
    dummy = Node(None)
    tail = dummy

    while a is not None and b is not None:
        if a.data <= b.data:
            tail.next = a
            a = a.next
        else:
            tail.next = b
            b = b.next
        tail = tail.next

    tail.next = a if a is not None else b
    return dummy.next


def _split_in_half(head: Node | None) -> tuple[Node | None, Node | None]:
    """
    Ділить список на дві половини (left, right).
    Для 0-1 елемента: (head, None)
    """
    if head is None or head.next is None:
        return head, None

    slow = head
    fast = head.next
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next

    right = slow.next
    slow.next = None
    return head, right


def merge_sort_linked_list(head: Node | None) -> Node | None:
    """
    Сортування злиттям (Merge Sort) для однозв'язного списку.
    Асимптотика: O(n log n) часу, O(log n) стек рекурсії, без додаткових масивів.
    """
    if head is None or head.next is None:
        return head

    left, right = _split_in_half(head)
    left_sorted = merge_sort_linked_list(left)
    right_sorted = merge_sort_linked_list(right)
    return merge_sorted_lists(left_sorted, right_sorted)


if __name__ == "__main__":
    ll = LinkedList([4, 2, 5, 3, 1, 3])
    print("Original:", ll.to_list())

    ll.head = reverse_linked_list(ll.head)
    print("Reversed:", ll.to_list())

    ll.head = merge_sort_linked_list(ll.head)
    print("Sorted:", ll.to_list())

    a = LinkedList([1, 3, 5]).head
    b = LinkedList([1, 2, 4, 6]).head
    merged = merge_sorted_lists(a, b)
    print("Merged sorted:", LinkedList.from_head(merged).to_list())


