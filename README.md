# SWE II MovieMatcher

## .env variables

### TMDB

To get the `TMDB_API_Read_Access_Token` and `TMDB_API_Key` token, you need to follow the steps listed [here](https://developer.themoviedb.org/docs/getting-started).

## Packages

For Python Packages, we use uv, for installation and dependency management refer to the [uv project](https://github.com/astral-sh/uv).

```bash
$ uv add ruff
Creating virtual environment at: .venv
Resolved 2 packages in 170ms
   Built example @ file:///home/user/example
Prepared 2 packages in 627ms
Installed 2 packages in 1ms
 + example==0.1.0 (from file:///home/user/example)
 + ruff==0.5.0

$ uv run ruff check
All checks passed!

$ uv lock
Resolved 2 packages in 0.33ms

$ uv sync
Resolved 2 packages in 0.70ms
Audited 1 package in 0.02ms
```
