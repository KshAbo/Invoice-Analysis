def score_span_against_field(span, field_cfg, embedder, field_embedding):
    """
    Returns semantic similarity score between span and field.
    """
    span_emb = embedder.embed([span["text"]])[0]
    return embedder.similarity(span_emb, field_embedding)
