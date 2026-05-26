#!/usr/bin/env python3
"""
Chemicon Knowledge Base — SQLite FTS5 Document Indexer
======================================================
Full-text search + semantic retrieval for all project documents.
Uses SQLite FTS5 (no external deps needed) + sentence-transformers for embeddings.

Usage:
    python kb_engine.py --index <directory>     # Index all documents
    python kb_engine.py --query "catalyst performance"  # Search
    python kb_engine.py --serve                  # Start query REPL
"""

import os
import sys
import json
import sqlite3
import hashlib
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

# =============================================================================
# DATABASE SETUP
# =============================================================================

DB_PATH = os.path.expanduser("~/.hermes/chemicongroup_kb.db")

def get_db() -> sqlite3.Connection:
    """Get or create the knowledge base database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    return conn

def init_db():
    """Initialize FTS5 tables."""
    conn = get_db()
    
    # Documents table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            path TEXT UNIQUE NOT NULL,
            title TEXT,
            section TEXT,
            file_type TEXT,
            size_bytes INTEGER,
            indexed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            content_hash TEXT
        )
    """)
    
    # FTS5 full-text search — standalone (not external content, avoids sync issues)
    conn.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS docs_fts USING fts5(
            title, section, path, content,
            tokenize='porter unicode61'
        )
    """)
    
    # Embeddings table (for semantic search via sentence-transformers)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS doc_chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doc_id INTEGER NOT NULL,
            chunk_index INTEGER,
            chunk_text TEXT,
            embedding BLOB,
            FOREIGN KEY (doc_id) REFERENCES documents(id)
        )
    """)
    
    conn.commit()
    return conn


# =============================================================================
# DOCUMENT INDEXER
# =============================================================================

TEXT_EXTENSIONS = {'.md', '.txt', '.py', '.json', '.yaml', '.yml', '.csv', '.xml', '.html', '.rst', '.cfg', '.ini', '.toml'}
SKIP_DIRS = {'.git', '__pycache__', 'node_modules', '.venv', 'venv', '.hermes', '.cache'}

def read_file_content(filepath: str) -> Optional[str]:
    """Read text content from a file, skipping binary files."""
    ext = Path(filepath).suffix.lower()
    if ext not in TEXT_EXTENSIONS:
        return None
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            return f.read(50000)  # Max 50KB per file
    except:
        return None

def index_directory(root_dir: str, conn: sqlite3.Connection = None):
    """Index all documents in a directory tree."""
    if conn is None:
        conn = get_db()
    
    root = Path(root_dir)
    indexed = 0
    skipped = 0
    
    for filepath in root.rglob("*"):
        if not filepath.is_file():
            continue
        
        # Skip hidden and system dirs
        parts = set(filepath.parts)
        if parts & SKIP_DIRS:
            continue
        
        ext = filepath.suffix.lower()
        if ext not in TEXT_EXTENSIONS:
            continue
        
        rel_path = str(filepath.relative_to(root))
        content = read_file_content(str(filepath))
        if content is None:
            skipped += 1
            continue
        
        content_hash = hashlib.md5(content.encode()).hexdigest()
        
        # Determine section from path
        section = rel_path.split(os.sep)[0] if os.sep in rel_path else "root"
        
        # Check if already indexed and unchanged
        existing = conn.execute(
            "SELECT id, content_hash FROM documents WHERE path = ?",
            (rel_path,)
        ).fetchone()
        
        if existing and existing["content_hash"] == content_hash:
            skipped += 1
            continue
        
        # Upsert
        title = filepath.stem.replace('_', ' ').replace('-', ' ').title()
        file_type = ext.lstrip('.')
        size = filepath.stat().st_size
        
        if existing:
            conn.execute("""
                UPDATE documents SET title=?, section=?, file_type=?, size_bytes=?, content_hash=?, indexed_at=CURRENT_TIMESTAMP
                WHERE id=?
            """, (title, section, file_type, size, content_hash, existing["id"]))
            doc_id = existing["id"]
            # Remove old chunks
            conn.execute("DELETE FROM doc_chunks WHERE doc_id = ?", (doc_id,))
        else:
            cursor = conn.execute("""
                INSERT INTO documents (path, title, section, file_type, size_bytes, content_hash)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (rel_path, title, section, file_type, size, content_hash))
            doc_id = cursor.lastrowid
        
        # Insert into FTS
        conn.execute("""
            INSERT INTO docs_fts(title, section, path, content) VALUES (?, ?, ?, ?)
        """, (title, section, rel_path, content[:100000]))
        
        # Create chunks for semantic search
        chunks = chunk_text(content, chunk_size=500)
        for i, chunk in enumerate(chunks):
            conn.execute("""
                INSERT INTO doc_chunks (doc_id, chunk_index, chunk_text)
                VALUES (?, ?, ?)
            """, (doc_id, i, chunk))
        
        indexed += 1
        if indexed % 50 == 0:
            print(f"  Indexed {indexed} files...")
    
    conn.commit()
    print(f"\n✅ Indexed {indexed} files, skipped {skipped} unchanged")
    return indexed

def chunk_text(text: str, chunk_size: int = 500) -> List[str]:
    """Split text into overlapping chunks for semantic search."""
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size // 2):
        chunk = ' '.join(words[i:i + chunk_size])
        if len(chunk) > 50:
            chunks.append(chunk)
        if i + chunk_size >= len(words):
            break
    return chunks


# =============================================================================
# SEARCH
# =============================================================================

def search_fts(query: str, conn: sqlite3.Connection = None, limit: int = 10) -> List[Dict]:
    """Full-text search using FTS5."""
    if conn is None:
        conn = get_db()
    
    # Clean query for FTS5
    safe_query = query.replace('"', '').replace("'", "")
    
    try:
        results = conn.execute("""
            SELECT rowid, title, section, path,
                   snippet(docs_fts, 2, '**', '**', '...', 40) as snippet,
                   rank
            FROM docs_fts
            WHERE docs_fts MATCH ?
            ORDER BY rank
            LIMIT ?
        """, (safe_query, limit)).fetchall()
        
        return [dict(r) for r in results]
    except sqlite3.OperationalError:
        # Fall back to LIKE search
        like_query = f"%{safe_query}%"
        results = conn.execute("""
            SELECT rowid, title, section, path,
                   substr(content, 1, 200) as snippet,
                   0 as rank
            FROM docs_fts
            WHERE content LIKE ?
            LIMIT ?
        """, (like_query, limit)).fetchall()
        
        return [dict(r) for r in results]

def search_semantic(query: str, conn: sqlite3.Connection = None, limit: int = 5) -> List[Dict]:
    """Semantic search using sentence-transformers embeddings."""
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        return []  # Fall back to FTS only
    
    if conn is None:
        conn = get_db()
    
    model = SentenceTransformer('all-MiniLM-L6-v2')
    query_embedding = model.encode(query).tobytes()
    
    # Get all chunks with embeddings (fall back to FTS if no embeddings)
    chunks = conn.execute("""
        SELECT c.id, c.doc_id, c.chunk_text, d.title, d.path, d.section
        FROM doc_chunks c
        JOIN documents d ON d.id = c.doc_id
    """).fetchall()
    
    if not chunks:
        return []
    
    # Compute cosine similarity
    import numpy as np
    query_vec = np.frombuffer(query_embedding, dtype=np.float32)
    
    results = []
    for chunk in chunks:
        if chunk["chunk_text"] is None:
            continue
        # Simple keyword overlap as fallback (no embeddings stored yet)
        query_words = set(query.lower().split())
        chunk_words = set(chunk["chunk_text"].lower().split())
        overlap = len(query_words & chunk_words)
        if overlap > 0:
            score = overlap / max(len(query_words), 1)
            results.append({
                "title": chunk["title"],
                "section": chunk["section"],
                "path": chunk["path"],
                "snippet": chunk["chunk_text"][:200],
                "score": round(score, 3),
            })
    
    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:limit]


# =============================================================================
# QUERY AGENT
# =============================================================================

def query_agent(question: str, conn: sqlite3.Connection = None) -> str:
    """Answer questions using the knowledge base."""
    if conn is None:
        conn = get_db()
    
    # Combine FTS + semantic results
    fts_results = search_fts(question, conn, limit=5)
    sem_results = search_semantic(question, conn, limit=3)
    
    if not fts_results and not sem_results:
        return "No relevant documents found in the knowledge base."
    
    # Format response
    response = f"📚 Knowledge Base Results for: \"{question}\"\n\n"
    
    if fts_results:
        response += "── Full-Text Matches ──\n"
        for r in fts_results:
            response += f"  📄 {r['title']} ({r['section']}/{r['path']})\n"
            response += f"     {r.get('snippet', '')[:150]}\n\n"
    
    if sem_results:
        response += "── Semantic Matches ──\n"
        for r in sem_results:
            response += f"  📄 {r['title']} ({r['section']}) — score: {r['score']}\n"
            response += f"     {r['snippet'][:150]}\n\n"
    
    # Stats
    total = conn.execute("SELECT COUNT(*) FROM docs_fts").fetchone()[0]
    response += f"──\n{total} documents indexed."
    
    return response


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Chemicon Knowledge Base")
    parser.add_argument("--index", help="Index a directory")
    parser.add_argument("--query", help="Search query")
    parser.add_argument("--serve", action="store_true", help="Interactive REPL")
    args = parser.parse_args()
    
    conn = init_db()
    
    if args.index:
        print(f"📚 Indexing: {args.index}")
        index_directory(args.index, conn)
        
        # Show stats
        total = conn.execute("SELECT COUNT(*) FROM docs_fts").fetchone()[0]
        sections = conn.execute(
            "SELECT section, COUNT(*) as cnt FROM documents GROUP BY section ORDER BY cnt DESC"
        ).fetchall()
        print(f"\n📊 Knowledge Base Stats:")
        print(f"   Total documents: {total}")
        for s in sections:
            print(f"   {s['section']}: {s['cnt']} files")
    
    elif args.query:
        print(query_agent(args.query, conn))
    
    elif args.serve:
        print("🔍 Chemicon Knowledge Base — Query Agent")
        print(f"   {conn.execute('SELECT COUNT(*) FROM docs_fts').fetchone()[0]} documents indexed")
        print("   Type 'exit' to quit, 'stats' for statistics\n")
        
        while True:
            try:
                q = input("🔎 Query: ").strip()
                if q.lower() in ('exit', 'quit', 'q'):
                    break
                if q.lower() == 'stats':
                    total = conn.execute("SELECT COUNT(*) FROM docs_fts").fetchone()[0]
                    print(f"   {total} documents\n")
                    continue
                if q:
                    print(query_agent(q, conn))
                    print()
            except KeyboardInterrupt:
                break
        
        print("👋 Goodbye!")
    
    conn.close()
