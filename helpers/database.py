"""Connection configuration for the local Toolshop database."""

from peewee import MySQLDatabase

from constants import DB_HOST
from constants import DB_NAME
from constants import DB_PASSWORD
from constants import DB_PORT
from constants import DB_TIMEOUT
from constants import DB_USER
from constants import ENVIRONMENT


def configure_database() -> MySQLDatabase:
    """Configure the connection to the dedicated local Toolshop database.

    Returns:
        The configured database object, without opening a connection.

    Raises:
        ValueError: The API points outside the local environment or the port is invalid.
    """
    if ENVIRONMENT != 'local':
        raise ValueError('Database access requires the dedicated local Toolshop environment')
    return MySQLDatabase(
        DB_NAME,
        host=DB_HOST,
        port=int(DB_PORT),
        user=DB_USER,
        password=DB_PASSWORD,
        connect_timeout=DB_TIMEOUT,
        read_timeout=DB_TIMEOUT,
        write_timeout=DB_TIMEOUT
    )
