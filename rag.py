# Local TF-IDF retrieval
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

class Retriever:
    def __init__(self, documents):
        if not documents:
            raise ValueError("Retriever needs at least one document.")
        self.documents = documents
        self.vectorizer = TfidfVectorizer(
            analyzer="char_wb", ngram_range=(3, 5),
            sublinear_tf=True, lowercase=True
        )
        self.matrix = self.vectorizer.fit_transform(
            [document.get("text", "") for document in documents]
        )

    def search(self, query, k, min_score=0.0):
        if not query or k <= 0:
            return []
        query_vector = self.vectorizer.transform([query])
        scores = (self.matrix @ query_vector.T).toarray().ravel()
        ranked = np.argsort(-scores, kind="stable")
        return [
            self.documents[index] for index in ranked if scores[index] > min_score
        ][:k]

def format_context(documents):
    return "\n\n".join(
        f"[Document {index + 1}]\n{document.get('text', '')}"
        for index, document in enumerate(documents)
    )
