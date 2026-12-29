import os, tempfile, pytest
from app import create_app

@pytest.fixture
def app():
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    application = create_app(db_path)
    application.config["TESTING"] = True
    yield application
    os.close(db_fd)
    os.unlink(db_path)

@pytest.fixture
def client(app):
    return app.test_client()
