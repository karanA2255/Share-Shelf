"""
Trie (Prefix Tree) data structure for fast search autocomplete and category lookup.
Time Complexity for search: O(L) where L is the length of the query string.
"""

class TrieNode:
    """Node in the Trie data structure."""
    def __init__(self):
        self.children = {}  # char -> TrieNode
        self.is_end_of_word = False
        # Store resource IDs that match or start with this path
        self.resource_ids = set()


class ResourceTrie:
    """
    Prefix tree index for resources.
    Allows O(L) prefix autocomplete and fuzzy token lookup.
    """
    def __init__(self):
        self.root = TrieNode()
        self.items_registry = {}  # id -> dict

    def _normalize(self, text: str) -> str:
        return ''.join(c.lower() for c in str(text) if c.isalnum() or c.isspace()).strip()

    def insert(self, text: str, resource_id: int):
        """
        Inserts words from resource title, category, and tags into the Trie.
        """
        tokens = self._normalize(text).split()
        for token in tokens:
            if not token:
                continue
            current = self.root
            current.resource_ids.add(resource_id)
            for char in token:
                if char not in current.children:
                    current.children[char] = TrieNode()
                current = current.children[char]
                current.resource_ids.add(resource_id)
            current.is_end_of_word = True

    def build_index(self, resources: list[dict]):
        """Indexes all active resources into the Trie."""
        self.root = TrieNode()
        self.items_registry = {r['id']: r for r in resources}
        for r in resources:
            # Index title
            if r.get('title'):
                self.insert(r['title'], r['id'])
            # Index category
            if r.get('category'):
                self.insert(r['category'], r['id'])
            # Index city
            if r.get('city'):
                self.insert(r['city'], r['id'])

    def search_prefix(self, prefix: str) -> list[int]:
        """
        Finds all resource IDs whose indexed words begin with the given prefix.
        Time Complexity: O(L) where L is prefix length.
        """
        cleaned = self._normalize(prefix)
        if not cleaned:
            return list(self.items_registry.keys())

        # For multi-word queries, search each word and compute intersection
        query_words = cleaned.split()
        candidate_sets = []

        for word in query_words:
            current = self.root
            found = True
            for char in word:
                if char not in current.children:
                    found = False
                    break
                current = current.children[char]
            if found:
                candidate_sets.append(current.resource_ids)
            else:
                return []

        if not candidate_sets:
            return []

        # Intersection of all matching token sets
        matched_ids = candidate_sets[0]
        for s in candidate_sets[1:]:
            matched_ids = matched_ids.intersection(s)

        return list(matched_ids)

    def autocomplete(self, query: str, limit: int = 8) -> list[dict]:
        """
        Returns full resource dictionaries matching the search prefix.
        """
        ids = self.search_prefix(query)
        results = []
        for rid in ids[:limit]:
            if rid in self.items_registry:
                results.append(self.items_registry[rid])
        return results

    def get_trie_summary(self) -> dict:
        """Returns statistics of the Trie for DSA inspection."""
        def count_nodes(node):
            count = 1
            for child in node.children.values():
                count += count_nodes(child)
            return count

        total_nodes = count_nodes(self.root)
        return {
            "total_nodes": total_nodes,
            "total_indexed_items": len(self.items_registry),
            "root_branches": list(self.root.children.keys())
        }
