"""Shared fixture for isolated SQLite tests."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src.database import db_context


class IsolatedDatabaseTestCase(unittest.TestCase):
    def setUp(self):
        super().setUp()
        directory = TemporaryDirectory(prefix="dec_test_")
        self.addCleanup(directory.cleanup)
        self.database_path = Path(directory.name) / "test.db"
        self.enterContext(patch.object(db_context, "DATABASE_DIRECTORY", self.database_path.parent))
        self.enterContext(patch.object(db_context, "DATABASE_PATH", self.database_path))
        db_context.Database.initialize()
