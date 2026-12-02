"""
Max-Heap based Priority Queue implementation for prioritizing urgent and older requests.
Implements Aging mechanism to prevent starvation of older low-priority requests.
"""
from datetime import datetime, timezone
import math

class RequestNode:
    """Represents a node in the Priority Queue Heap."""
    def __init__(self, request_data: dict):
        self.data = request_data
        self.request_id = request_data.get('id')
        self.title = request_data.get('title')
        self.category = request_data.get('needed_category')
        self.urgency_level = request_data.get('urgency_level', 'Medium')
        self.created_at = request_data.get('created_at')
        self.priority_score, self.score_breakdown = self._compute_priority_score()

    def _compute_priority_score(self) -> tuple[float, dict]:
        """
        Calculates priority score using Urgency Base Weight + Aging Factor.
        Score = Base_Urgency + (Days_Waiting * Aging_Factor)
        """
        urgency_weights = {
            'Critical': 100.0,
            'High': 75.0,
            'Medium': 45.0,
            'Low': 20.0
        }
        base_weight = urgency_weights.get(self.urgency_level, 45.0)

        # Calculate days waiting
        days_waiting = 0.0
        if self.created_at:
            try:
                if isinstance(self.created_at, str):
                    # Handle multiple datetime formats
                    clean_str = self.created_at.replace("Z", "+00:00")
                    if "." in clean_str:
                        clean_str = clean_str.split(".")[0]
                    created_dt = datetime.fromisoformat(clean_str)
                else:
                    created_dt = self.created_at

                # Calculate diff in days
                diff = (datetime.now() - created_dt).total_seconds() / 86400.0
                days_waiting = max(0.0, diff)
            except Exception:
                days_waiting = 0.0

        # Aging factor: +5 priority points per day waiting (anti-starvation policy)
        aging_factor = 5.0
        aging_bonus = round(days_waiting * aging_factor, 1)

        total_score = round(base_weight + aging_bonus, 1)

        breakdown = {
            "urgency_level": self.urgency_level,
            "base_urgency_score": base_weight,
            "days_waiting": round(days_waiting, 2),
            "aging_factor": aging_factor,
            "aging_bonus": aging_bonus,
            "final_score": total_score
        }
        return total_score, breakdown

    def __lt__(self, other):
        # Comparison for Heap: higher score has higher priority
        return self.priority_score < other.priority_score

    def __repr__(self):
        return f"<RequestNode id={self.request_id} title='{self.title}' score={self.priority_score}>"


class MaxHeapPriorityQueue:
    """
    Max-Heap Implementation from scratch for Resource Request prioritization.
    Array-based binary heap with complete tree properties.
    """
    def __init__(self):
        self.heap: list[RequestNode] = []

    def _parent(self, i: int) -> int:
        return (i - 1) // 2

    def _left_child(self, i: int) -> int:
        return 2 * i + 1

    def _right_child(self, i: int) -> int:
        return 2 * i + 2

    def is_empty(self) -> bool:
        return len(self.heap) == 0

    def size(self) -> int:
        return len(self.heap)

    def peek(self) -> RequestNode | None:
        """Returns the highest priority request without removing it. O(1) time."""
        if self.heap:
            return self.heap[0]
        return None

    def push(self, request_data: dict) -> RequestNode:
        """
        Inserts a new request into the Max-Heap.
        Time Complexity: O(log N).
        """
        node = RequestNode(request_data)
        self.heap.append(node)
        self._sift_up(len(self.heap) - 1)
        return node

    def pop(self) -> RequestNode | None:
        """
        Removes and returns the highest priority request from the Max-Heap.
        Time Complexity: O(log N).
        """
        if not self.heap:
            return None
        if len(self.heap) == 1:
            return self.heap.pop()

        max_node = self.heap[0]
        # Move last element to root and sift down
        self.heap[0] = self.heap.pop()
        self._sift_down(0)
        return max_node

    def _sift_up(self, index: int):
        """Restores heap invariant upward. O(log N)."""
        current = index
        while current > 0:
            parent_idx = self._parent(current)
            if self.heap[current].priority_score > self.heap[parent_idx].priority_score:
                # Swap
                self.heap[current], self.heap[parent_idx] = self.heap[parent_idx], self.heap[current]
                current = parent_idx
            else:
                break

    def _sift_down(self, index: int):
        """Restores heap invariant downward. O(log N)."""
        size = len(self.heap)
        current = index

        while True:
            left = self._left_child(current)
            right = self._right_child(current)
            largest = current

            if left < size and self.heap[left].priority_score > self.heap[largest].priority_score:
                largest = left

            if right < size and self.heap[right].priority_score > self.heap[largest].priority_score:
                largest = right

            if largest != current:
                self.heap[current], self.heap[largest] = self.heap[largest], self.heap[current]
                current = largest
            else:
                break

    def build_heap(self, requests_list: list[dict]):
        """
        Builds heap from an arbitrary list of requests.
        Time Complexity: O(N) using bottom-up heapification.
        """
        self.heap = [RequestNode(r) for r in requests_list]
        for i in range(len(self.heap) // 2 - 1, -1, -1):
            self._sift_down(i)

    def get_sorted_priorities(self) -> list[dict]:
        """
        Returns all requests ordered from highest priority to lowest (HeapSort concept).
        Non-destructive copy. Time Complexity: O(N log N).
        """
        # Create a copy of the heap array
        copy_queue = MaxHeapPriorityQueue()
        copy_queue.heap = list(self.heap)
        
        sorted_results = []
        while not copy_queue.is_empty():
            node = copy_queue.pop()
            if node:
                res = dict(node.data)
                res['priority_score'] = node.priority_score
                res['score_breakdown'] = node.score_breakdown
                sorted_results.append(res)
        return sorted_results

    def get_heap_tree_structure(self) -> list[dict]:
        """
        Returns array representation with parent/child relationship data
        for UI visualization in the DSA inspector.
        """
        tree_nodes = []
        for idx, node in enumerate(self.heap):
            left_idx = self._left_child(idx)
            right_idx = self._right_child(idx)
            tree_nodes.append({
                "index": idx,
                "id": node.request_id,
                "title": node.title,
                "urgency": node.urgency_level,
                "score": node.priority_score,
                "parent_index": self._parent(idx) if idx > 0 else None,
                "left_child_index": left_idx if left_idx < len(self.heap) else None,
                "right_child_index": right_idx if right_idx < len(self.heap) else None,
                "level": math.floor(math.log2(idx + 1)) if idx >= 0 else 0
            })
        return tree_nodes
