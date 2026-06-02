from vector_store import VectorStore

store = VectorStore("index_data")
results = store.query("Software Engineer")
print(results)
