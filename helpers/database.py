"""Peewee mappings for the test-owned reference data in Toolshop."""

from peewee import CharField
from peewee import Model
from peewee import MySQLDatabase

# Connections are opened only when a test requests the database fixture.
database = MySQLDatabase(None)


class DatabaseModel(Model):
    """Base for tables managed by Laravel migrations."""

    id = CharField(primary_key=True, max_length=26)

    # Peewee reads model metadata dynamically.
    class Meta:  # noqa
        database = database


class User(DatabaseModel):
    """Fields needed to create a test administrator."""

    # Fields are referenced by name in Peewee insert calls.
    first_name = CharField()  # noqa
    last_name = CharField()  # noqa
    email = CharField()
    password = CharField()
    role = CharField()  # noqa

    # Peewee reads model metadata dynamically.
    class Meta:  # noqa
        table_name = 'users'  # noqa


class ProductImage(DatabaseModel):
    """Fields returned for a product image."""

    # Fields are referenced by name in Peewee insert calls.
    by_name = CharField()  # noqa
    by_url = CharField()  # noqa
    source_name = CharField()  # noqa
    source_url = CharField()  # noqa
    file_name = CharField()  # noqa
    title = CharField()  # noqa

    # Peewee reads model metadata dynamically.
    class Meta:  # noqa
        table_name = 'product_images'  # noqa
