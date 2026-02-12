import json
import random
from collections import defaultdict

class RLBookRecommender:
    def __init__(self, books_path, counts_path, category_field='publisher', epsilon=0.1):
        self.books_path = books_path
        self.counts_path = counts_path
        self.category_field = category_field
        self.epsilon = epsilon
        self.books = self._load_books()
        self.counts = self._load_counts()

    def _load_books(self):
        with open(self.books_path, 'r') as f:
            return json.load(f)

    def _load_counts(self):
        try:
            with open(self.counts_path, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return defaultdict(lambda: defaultdict(int))

    def save_counts(self):
        # Convert defaultdicts to dicts for JSON serialization
        counts_dict = {cat: dict(books) for cat, books in self.counts.items()}
        with open(self.counts_path, 'w') as f:
            json.dump(counts_dict, f, indent=2)

    def record_selection(self, book_id, category_value):
        if category_value not in self.counts:
            self.counts[category_value] = defaultdict(int)
        self.counts[category_value][str(book_id)] += 1
        self.save_counts()

    def recommend(self, category_value, n=3):
        counts = self.counts.get(category_value, {})
        # Find the king (book with highest count)
        king_id = None
        max_count = -1
        for book in self.books:
            c = counts.get(str(book['id']), 0)
            if c > max_count:
                max_count = c
                king_id = book['id']
        # Always include the king if there is one
        king_book = next((b for b in self.books if b['id'] == king_id), None) if king_id is not None else None
        # Prepare challengers (exclude king)
        challengers = [b for b in self.books if b['id'] != king_id]
        # Weighted random selection for challengers
        weights = [counts.get(str(b['id']), 1) for b in challengers]  # At least 1 for unseen
        selected = []
        if king_book:
            selected.append(king_book)
        k = n - len(selected)
        if challengers and k > 0:
            # Normalize weights
            total = sum(weights)
            if total == 0:
                chosen = random.sample(challengers, min(k, len(challengers)))
            else:
                chosen = random.choices(challengers, weights=weights, k=min(k, len(challengers)))
            # Avoid duplicates
            seen_ids = set([b['id'] for b in selected])
            for b in chosen:
                if b['id'] not in seen_ids:
                    selected.append(b)
                    seen_ids.add(b['id'])
                if len(selected) >= n:
                    break
        # If not enough, fill with random
        while len(selected) < n and len(selected) < len(self.books):
            b = random.choice(self.books)
            if b not in selected:
                selected.append(b)
        return selected

    def print_counts(self):
        for cat, books in self.counts.items():
            print(f'Category: {cat}')
            for book_id, count in books.items():
                print(f'  Book ID {book_id}: {count}')

if __name__ == '__main__':
    recommender = RLBookRecommender('book_collection.json', 'book_selection_counts.json')
    # Example usage:
    # Simulate a selection
    recommender.record_selection(book_id=74, category_value='Penguin Books')
    # Recommend books for a category
    recs = recommender.recommend('Penguin Books')
    print('Recommended books:', [b['title'] for b in recs])
    # Print counts
    recommender.print_counts()
