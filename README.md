# GitHub Analytics Pipeline

A data pipeline that fetches repository statistics, contributor data, and commit activity from the GitHub API, transforms it into clean relational data, and loads it into PostgreSQL.

Built as a portfolio project to demonstrate production-quality data engineering fundamentals: API integration with proper rate-limit handling, data validation and transformation, relational schema design, and automated testing.

---

## What It Does

For a configurable list of GitHub repositories, the pipeline:

1. **Fetches** repository info, contributors, and 52 weeks of commit activity from GitHub's REST API
2. **Transforms** the raw, nested API responses into clean, validated, flat records
3. **Loads** the results into three related PostgreSQL tables

```
config.json → fetcher.py → processor.py → storage.py → PostgreSQL
                              ↑
                          logger.py (used throughout)
```

---

## Architecture

| File | Responsibility |
|---|---|
| `logger.py` | Shared logging setup (rotating file handler + console output) used by every module |
| `fetcher.py` | All GitHub API communication — headers, rate limiting, pagination, retries |
| `processor.py` | Pure transformation functions — validation, flattening, type conversion |
| `models.py` | SQLAlchemy ORM models defining the PostgreSQL schema |
| `storage.py` | Database session management and persistence logic |
| `main.py` | Orchestrates the full pipeline end to end |

### Database Schema

Three tables, connected through a foreign key relationship:

```
repos (repo_id PK)
   │
   ├──< contributors (repo_id FK)
   │
   └──< commit_activity (repo_id FK)
```

`repos.repo_id` uses GitHub's own repository ID as a natural primary key, so re-running the pipeline updates existing repos rather than duplicating them. `contributors` and `commit_activity` use surrogate auto-incrementing keys, since no single field in either table is naturally unique across repos.

---

## Design Decisions Worth Highlighting

**Rate limiting reads GitHub's own response headers** (`X-RateLimit-Remaining`, `X-RateLimit-Reset`) rather than maintaining a manual request counter — the pipeline sleeps for the exact number of seconds until reset, calculated from GitHub's own data, instead of guessing a fixed wait time.

**Identity fields vs. descriptive fields are validated differently.** A repo missing its ID or name fails validation entirely and is skipped, since there's nothing meaningful to link other data to. A repo missing its star count or language gets a logged default and continues processing — losing one descriptive field shouldn't discard an otherwise-valid record.

**Every transform function is pure** — same input always produces the same output, with no network calls or side effects. This makes the entire transformation layer testable offline, with no dependency on GitHub's API or rate limits.

**GitHub's stats endpoint returns `202 Accepted`** while it computes commit activity asynchronously. The fetcher retries up to three times with a short delay, a real pattern for working with async API responses.

---

## Setup

### Prerequisites
- Python 3.10+
- PostgreSQL, installed and running locally

### Installation

```bash
pip install -r requirements.txt
```

### Configuration

Create a `.env` file in the project root (never committed — see `.gitignore`):

```
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=github_analytics
```

Edit `config.json` to set which repositories to track and API settings (page size, base URL).

### Running

```bash
python main.py
```

This creates the database tables if they don't already exist, fetches data for every repo in `config.json`, transforms it, and saves it to PostgreSQL. Logs are written to both the console and `logs/pipeline.log`.

---

## Testing

```bash
pytest test_processor.py -v
```

Tests cover the transformation layer — date parsing, identity validation, missing-field defaults, and the pagination-adjacent week-numbering logic in commit activity processing. Since transform functions are pure, tests run entirely offline in milliseconds, with no API calls involved.

---

## What I'd Improve With More Time

- **Concurrency** — fetching is currently sequential; since it's I/O-bound (waiting on network responses), a `ThreadPoolExecutor` would meaningfully reduce total runtime for larger repo lists
- **Migrations** — schema changes currently require manual intervention; a tool like Alembic would handle versioned schema changes safely
- **Deduplication on re-run** — `repos` correctly updates on re-run via `session.merge()`, but `contributors` and `commit_activity` currently insert fresh rows each run rather than updating existing ones
- **Incremental loading** — the pipeline currently re-fetches everything on every run; using GitHub's `since` parameters would allow fetching only what's changed

---

## Tech Stack

Python · SQLAlchemy · PostgreSQL · pytest · GitHub REST API
