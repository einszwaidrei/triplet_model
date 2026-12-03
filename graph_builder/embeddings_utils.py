from sentence_transformers import SentenceTransformer

embedding_model = SentenceTransformer('DeepPavlov/rubert-base-cased-sentence')


def triplet_to_text(triplet: dict) -> str:
    return f"{triplet['subject']} {triplet['predicate']} {triplet['object']}"
