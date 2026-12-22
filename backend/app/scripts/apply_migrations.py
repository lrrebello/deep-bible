"""Cria o banco (se o usuário tiver permissão) e aplica migrações SQL versionadas."""
from pathlib import Path
import psycopg
from psycopg import errors, sql
from psycopg.conninfo import conninfo_to_dict
from app.core.config import settings


def connect_or_create_database(dsn: str):
    try:
        return psycopg.connect(dsn, autocommit=False)
    except (errors.InvalidCatalogName, psycopg.OperationalError) as exc:
        # Banco inexistente chega como InvalidCatalogName (3D000) em alguns
        # caminhos e como OperationalError genérico em outros; só tentamos
        # criar quando é esse o problema, sem mascarar falha de conexão.
        if getattr(exc, "sqlstate", None) != "3D000" and "does not exist" not in str(exc):
            raise
        options = conninfo_to_dict(dsn)
        database_name = options.get("dbname")
        if not database_name:
            raise
        admin_options = dict(options)
        admin_options["dbname"] = "postgres"
        print(f"O banco {database_name!r} ainda não existe. Tentando criá-lo...")
        with psycopg.connect(**admin_options, autocommit=True) as admin_connection:
            admin_connection.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(database_name)))
        return psycopg.connect(dsn, autocommit=False)


def main():
    migration_dir = Path(__file__).resolve().parents[3] / "database" / "migrations"
    migration_dir = migration_dir.resolve()
    files = sorted(migration_dir.glob("*.sql"))
    if not files:
        raise SystemExit(f"Nenhuma migração encontrada em {migration_dir}")
    dsn = settings.database_url.replace("postgresql+psycopg://", "postgresql://", 1)
    print(f"Conectando ao PostgreSQL: {dsn.split('@')[-1]}")
    with connect_or_create_database(dsn) as conn:
        for path in files:
            print(f"Aplicando {path.name}...")
            conn.execute(path.read_text(encoding="utf-8"), prepare=False)
        conn.commit()
    # Backfill idempotente: estudo legado sem study_passages ganha a
    # passagem derivada do conteúdo/rótulo, para a ordem bíblica da
    # biblioteca não jogá-lo para o fim. Não toca conteúdo publicado.
    from app.db.session import SessionLocal
    from app.services.bible.passage_backfill import backfill_study_passages
    with SessionLocal() as db:
        inserted = backfill_study_passages(db)
        db.commit()
    if inserted:
        print(f"Passagens legadas preenchidas: {inserted}.")
    print("Migrações aplicadas com sucesso.")


if __name__ == "__main__":
    main()
