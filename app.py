from flask import Flask, jsonify, request
from rl_agent import RLBookRecommender

app = Flask(__name__)
recommender = RLBookRecommender('book_collection.json', 'book_selection_counts.json')

@app.route('/api/recommendations', methods=['GET'])
def get_recommendations():
    category = request.args.get('category', 'Penguin Books')  # Default for demo
    n = int(request.args.get('n', 3))
    recs = recommender.recommend(category, n)
    return jsonify(recs)

@app.route('/api/select', methods=['POST'])
def record_selection():
    data = request.json
    book_id = data.get('book_id')
    category = data.get('category')
    if book_id is None or category is None:
        return jsonify({'error': 'Missing book_id or category'}), 400
    recommender.record_selection(book_id, category)
    return jsonify({'status': 'success'})

if __name__ == '__main__':
    app.run(debug=True)
