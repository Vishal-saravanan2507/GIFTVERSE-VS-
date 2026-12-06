from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context
from sqlmodel import SQLModel

config=context.config
if config.config_file_name:
    fileConfig(config.config_file_name)

import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"backend"))
from app.main import Campaign, HamperOption, HamperItem, Recipient, PortalToken, RecipientResponse, RFQ, Quote, SubstitutionEvent, CircularOptIn, QRPackage, AuditLog

target_metadata=SQLModel.metadata

def run_migrations_online():
    connectable=engine_from_config(config.get_section(config.config_ini_section),prefix="sqlalchemy.",poolclass=pool.NullPool)
    with connectable.connect() as connection:
        context.configure(connection=connection,target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()

run_migrations_online()
