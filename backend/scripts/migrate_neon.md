# Apply Alembic migrations to Neon

Run migrations from a trusted local shell before deploying the Vercel backend. The migration history creates the PostgreSQL schema, enables pgvector, and loads the sample inventory records. The API does not run migrations at startup.

1. Copy the pooled connection string from your Neon project. Use a URL with the `postgresql://` or `postgres://` scheme and TLS enabled.
2. From the repository root, activate the backend environment and run:

   ```powershell
   Set-Location backend
   .\.venv\Scripts\Activate.ps1
   $env:DATABASE_URL = "postgresql://USER:PASSWORD@YOUR-POOLER-HOST.neon.tech/DATABASE?sslmode=require"
   alembic upgrade head
   ```

   If Alembic is not installed yet, run `python -m pip install -r requirements-dev.txt` first.
3. Confirm the command finishes at revision `0002_sample_data`. The database URL is normalized to the Psycopg 3 SQLAlchemy driver and Neon connections require SSL.
4. Clear the shell variable after migration if it is no longer needed:

   ```powershell
   Remove-Item Env:DATABASE_URL
   ```

Never commit the Neon connection string or place it in a checked-in environment file.
