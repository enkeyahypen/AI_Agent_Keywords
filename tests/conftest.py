import os
import pytest

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_seo_agent.db")


@pytest.fixture(autouse=True)
def setup_db():
    from shared.database import init_db, get_engine, Base
    import shared.db_models  # noqa: F401

    engine = get_engine()
    Base.metadata.drop_all(bind=engine)
    init_db()
    yield
    Base.metadata.drop_all(bind=engine)
