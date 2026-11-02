"""docassist: the Nabaa Water Services document assistant.

Pipeline:
    loader (Markdown files + catalog) -> chunker -> arabic (normalisation)
    -> embedder (Ollama) -> store (numpy vectors + BM25) -> retriever (hybrid, roles, gate)
    -> prompting (numbered sources) -> answer (Ollama chat, citations)

Public API (keep these names and signatures, other tools depend on them):
    loader.load_documents(folder=None) -> list[Document]
    chunker.chunk_document(doc, size=None, overlap=None) -> list[Chunk]
    embedder.embed_documents(texts) -> np.ndarray ; embedder.embed_query(text) -> np.ndarray
    retriever.Index.build(folder=None) -> Index
    retriever.retrieve(index, question, role, k=None) -> Retrieval(hits, abstain, best_similarity)
    prompting.build_prompt(question, hits) -> messages ; prompting.citation_map(hits)
    prompting.resolve_citations(answer_text, hits) -> list[str]
    answer.ask(index, question, role, use_llm=True) -> Answer
"""
