import os

import numpy as np
import pytest
from sqlalchemy import create_engine, text

from setu.efficiency import measure_dimensions


def test_efficiency_rejects_bad_dimensions_before_database_work():
    with pytest.raises(ValueError, match='dimension'):
        measure_dimensions(None, np.ones((2, 2)), np.ones((1, 2)), ['a', 'b'], [3], 2)


@pytest.mark.integration
def test_efficiency_measures_actual_relations_and_cleans_temporary_tables():
    url = os.environ.get('SETU_TEST_DATABASE_URL')
    if not url:
        pytest.skip('SETU_TEST_DATABASE_URL required')
    engine = create_engine(url)
    try:
        # A new CI database has no extension yet; never rely on another test's setup.
        with engine.begin() as connection:
            connection.execute(text('CREATE EXTENSION IF NOT EXISTS vector'))
        vectors = np.ones((2, 768), dtype=np.float32)
        vectors[1, 0] = 2
        result = measure_dimensions(engine, vectors, vectors, ['a', 'b'], [768, 128], 3)
        assert [r['raw_vector_bytes'] for r in result] == [6144, 1024]
        assert all(r['total_relation_bytes'] > r['raw_vector_bytes'] for r in result)
        assert all(r['samples'] == 3 and r['sql_p50_ms'] > 0 for r in result)
        with engine.connect() as connection:
            assert connection.execute(text("SELECT count(*) FROM pg_class WHERE relname "
                                           "LIKE 'setu_measure_%' AND relnamespace = "
                                           "pg_my_temp_schema()")).scalar_one() == 0
    finally:
        engine.dispose()
