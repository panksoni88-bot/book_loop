
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def prepare_book_text(book):
    return (
        str(getattr(book, "title", "")) + " " +
        str(getattr(book, "author", "")) + " " +
        str(getattr(book, "category", "")) + " " +
        str(getattr(book, "description", ""))
    )


def get_similarity_scores(books):
    texts = [prepare_book_text(book) for book in books]

    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(texts)

    similarity_matrix = cosine_similarity(tfidf_matrix)

    return similarity_matrix, vectorizer, tfidf_matrix


def smart_search(query, books, top_n=5):
    if not books or not query.strip():
        return []

    try:
        similarity_matrix, vectorizer, tfidf_matrix = (
            get_similarity_scores(books)
        )
    except ValueError:
        return []

    query_vector = vectorizer.transform([query])

    scores = cosine_similarity(
        query_vector, tfidf_matrix
    )[0]

    results = sorted(
        range(len(books)),
        key=lambda i: scores[i],
        reverse=True
    )

    return [
        books[i] for i in results[:top_n]
        if scores[i] > 0
    ]


def recommend_books(book_index, books, top_n=4):
    if not books or book_index >= len(books):
        return []

    try:
        similarity_matrix, vectorizer, tfidf_matrix = (
            get_similarity_scores(books)
        )
    except ValueError:
        return []

    scores = similarity_matrix[book_index]

    results = sorted(
        range(len(books)),
        key=lambda i: scores[i],
        reverse=True
    )

    return [
        books[i] for i in results
        if i != book_index and scores[i] > 0
    ][:top_n]
