
from alembic import context

from app import models
from app.config import settings
from app.database import Base, engine


config = context.config

# Read database URL from BINA settings.
# Escape percent signs for Alembic configuration.
config.set_main_option(
    "sqlalchemy.url",
    settings.database_url.replace("%", "%%")
)

# Load all SQLAlchemy models.
target_metadata = Base.metadata


def run_migrations_offline():
    url = settings.database_url

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        include_schemas=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            include_schemas=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
