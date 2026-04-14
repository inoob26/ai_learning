import logging
from collections.abc import Sequence

import numpy as np
from psycopg2.extras import execute_values

from db import get_connection
from schemas.search import NearestChunk

logger = logging.getLogger(__name__)

INSERT_CHUNKS_SQL = "INSERT INTO documents (text, embedding) VALUES %s"
NEAREST_CHUNKS_SQL = (
    "SELECT text, embedding <=> %s::vector AS distance "
    "FROM documents ORDER BY distance LIMIT %s"
)
DEFAULT_NEAREST_LIMIT = 3


class DocumentRepository:
    """Persistence layer for document chunks and their embeddings."""

    def add_chunks(self, items: Sequence[tuple[str, np.ndarray]]) -> None:
        """Bulk insert chunks with `execute_values`.

        Why execute_values: one round-trip and one prepared statement for the
        whole batch instead of N separate INSERTs. For a 100-chunk document
        that's the difference between ~100 network round-trips and 1.
        """
        if not items:
            return

        rows = [(text, str(embedding.tolist())) for text, embedding in items]
        with get_connection() as conn:
            with conn.cursor() as cur:
                execute_values(cur, INSERT_CHUNKS_SQL, rows)
            conn.commit()

    def find_nearest(
        self,
        embedding: np.ndarray,
        limit: int = DEFAULT_NEAREST_LIMIT,
    ) -> list[NearestChunk]:
        embedding_str = str(embedding.tolist())
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(NEAREST_CHUNKS_SQL, (embedding_str, limit))
                rows = cur.fetchall()

        return [NearestChunk(text=row[0], distance=float(row[1])) for row in rows]
