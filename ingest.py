import os
import json
import pathlib
import zipfile
import argparse

# directory = os.path.dirname(os.path.abspath(sop_docs_cleaned))

import numpy as np
import faiss
import docx
from pdfminer.high_level import extract_text as pdf_extract
from sentence_transformers import SentenceTransformer

# Directory to save FAISS index and metadata
INDEX_DIR = 'index_data'

def unzip_docs(zip_path, extract_dir):
    """Extracts a zip file if provided."""
    if zip_path and zip_path.endswith('.zip'):
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        return extract_dir
    return zip_path

def read_docx(path):
    """Reads a .docx file and returns its text content."""
    doc = docx.Document(path)
    return '\n'.join(p.text for p in doc.paragraphs)

def read_file(path):
    """Reads a file (PDF, DOCX, or TXT) and returns its content."""
    p = pathlib.Path(path)
    if p.suffix.lower() == '.pdf':
        return pdf_extract(path)
    elif p.suffix.lower() in ['.docx', '.doc']:
        try:
            return read_docx(path)
        except Exception:
            return ''
    else:
        return p.read_text(encoding='utf-8', errors='replace')

def chunk_text(text, chunk_size=400, overlap=50):
    """Splits text into overlapping chunks of words."""
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = ' '.join(words[i:i + chunk_size])
        chunks.append(chunk)
        i += chunk_size - overlap
    return chunks

def build_index(docs_dir):
    os.makedirs(INDEX_DIR, exist_ok=True)

    # Load embedding model
    model = SentenceTransformer('all-MiniLM-L6-v2')

    texts = []
    metadatas = []

    # Walk through all files in the documents directory
    for root, _, files in os.walk(docs_dir):
        for f in files:
            path = os.path.join(root, f)
            try:
                txt = read_file(path)
            except Exception as e:
                print('Failed to read', path, e)
                continue

            if not txt.strip():
                continue

            chunks = chunk_text(txt)

            for idx, ch in enumerate(chunks):
                texts.append(ch)
                metadatas.append({
                    'source': os.path.relpath(path, docs_dir),
                    'chunk': idx
                })

    print(f'Preparing embeddings for {len(texts)} chunks...')

    # Generate embeddings
    embeds = model.encode(texts, show_progress_bar=True, convert_to_numpy=True)

    # Normalize embeddings for cosine similarity
    faiss.normalize_L2(embeds)
    dim = embeds.shape[1]

    # Build FAISS index
    index = faiss.IndexFlatIP(dim)
    index.add(embeds)

    # Save FAISS index + metadata
    faiss.write_index(index, os.path.join(INDEX_DIR, 'faiss.index'))
    np.save(os.path.join(INDEX_DIR, 'embeds.npy'), embeds)

    with open(os.path.join(INDEX_DIR, 'meta.json'), 'w', encoding='utf-8') as fh:
        json.dump({'texts': texts, 'metadatas': metadatas}, fh, ensure_ascii=False, indent=2)

    print('Index saved to', INDEX_DIR)

def query_index(query, top_k=5):
    """Loads index + metadata, runs semantic search."""
    model = SentenceTransformer('all-MiniLM-L6-v2')

    index = faiss.read_index(os.path.join(INDEX_DIR, 'faiss.index'))
    with open(os.path.join(INDEX_DIR, 'meta.json'), 'r', encoding='utf-8') as fh:
        meta = json.load(fh)

    texts, metadatas = meta['texts'], meta['metadatas']

    q_emb = model.encode([query], convert_to_numpy=True)
    faiss.normalize_L2(q_emb)

    D, I = index.search(q_emb, top_k)
    results = []
    for score, idx in zip(D[0], I[0]):
        results.append({
            'score': float(score),
            'text': texts[idx],
            'metadata': metadatas[idx]
        })
    return results

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--zip', default=None, help='Path to SOP zip file (optional)')
    parser.add_argument('--docs', default=None, help='Path to SOP docs folder (optional)')
    parser.add_argument('--extract_dir', default='input_docs', help='Where to extract SOP files if using zip')
    parser.add_argument('--query', type=str, default=None, help='Query text for searching the SOP index')
    parser.add_argument('--topk', type=int, default=3, help='Number of results to return')
    parser.add_argument('--rebuild', action='store_true', help='Force rebuild of index even if it exists')
    args = parser.parse_args()

    # Decide docs_dir
    if args.zip:
        docs_dir = unzip_docs(args.zip, args.extract_dir)
    elif args.docs:
        docs_dir = args.docs
    else:
        raise ValueError("Please provide either --zip or --docs")

    # Build index if missing or forced
    if args.rebuild or not os.path.exists(os.path.join(INDEX_DIR, 'faiss.index')):
        build_index(docs_dir)

    # Run query if provided
    if args.query:
        results = query_index(args.query, top_k=args.topk)
        for r in results:
            print("\nResult:", r['text'][:200], "...", r['metadata'])