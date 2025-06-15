# SWE II MovieMatcher

## .env variables

### TMDB

To get the `TMDB_API_KEY` token, you need to follow the steps in the
[TMDB getting started guide](https://developer.themoviedb.org/docs/getting-started).

## Packages

For Python Packages, we use uv, for installation and dependency management refer
to the [uv project](https://github.com/astral-sh/uv).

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

## Linting & Formatting

For linting and formatting, we use ruff, wich can be installed via uv or pip.

To check the codebase for linting errors, run:

```bash
uvx ruff check
```

To format the codebase, run:

```bash
uvx ruff format
```

To check the formatting of the codebase, run:

```bash
uvx ruff format --check
```

## Pre-commit

To use the pre-commit hooks, run:

Install pre-commit via uv or pip:

```bash
uv add pre-commit
```

or if already added to uv:

```bash
uv sync
```

Install the pre-commit hooks:

```bash
pre-commit install
```

To uninstall the pre-commit hooks, run:

```bash
pre-commit uninstall
```

## Logging

To implement logging, setup logging in the main module with:

```python
from logging_config import setup_logging

setup_logging(console_level="DEBUG", file_level="DEBUG", app_name="app")
```

This will handle everything and when you want to log anything, just import the
normal logger from logging like this:

```python
from loguru import logger

logger.info("Information")
logger.debug("Debug")
logger.warning("Warning")
logger.error("Error")
logger.critical("Critical")
logger.success("Success")
```

The logging also comes with a `@logger.catch` decorator that will help to catch
errors better and speed up debugging.

As an example:

```python
# This annotation is needed for displaying the entire stack trace
# reraise=False: is for suppressing the default python exception,
#  so you dont see the loguru exception and then the "less informative"
#  python exception
@logger.catch(reraise=False)
def logger_example(value: int) -> float:
    """
        Example function to demonstrate logging.
    """
    logger.info(f"Value: {value}")
    example_calculation = 420 / value
    logger.success(f"Calculation successful: {example_calculation}")
    return example_calculation
```

Returns on `logger_example(0)`

```bash
2025-04-18 21:38:10.248 | INFO     | __main__:logger_example:48 - Value: 0
2025-04-18 21:38:10.249 | ERROR    | __main__:<module>:53 - An error has been caught in function '<module>', process 'MainProcess' (818366), thread 'MainThread' (140173461259200):
Traceback (most recent call last):

> File "/home/example/src/code/loguru_test/logging_config.py", line 53, in <module>
    logger_example(0)
    └ <function logger_example at 0x7f7caba3ba60>

  File "/home/example/src/code/loguru_test/logging_config.py", line 49, in logger_example
    example_calculation = 420 / value
                                └ 0

ZeroDivisionError: division by zero
```

## Config

To use the config, just import the `settings` object from the `app.config`
module.

```python
from app.config import settings
```

The config is loaded from the `.env` file and is automatically loaded so you
dont need to do anything else.

To use the config in a function, just do:

```python
from app.config import settings

# Example usage
logger.info(f"DB_DATABASE: {settings.DB_DATABASE}")
```

To expand the config, just add a new variable to the `Settings` class in the
`app.config` module.

```python
class Settings(BaseSettings):
    NEW_VARIABLE: str = "new_value" # "new_value" is the default value if not set in the .env file
```

## Singleton

To use the instances like `MovieRepository`, `UserRepository`,
`DatabaseConnector` or `TMBDBInterface` use the following:

UserRepository:

```python
user_repository = user_repo()
```

MovieRepository

```python
movie_repository = movie_repo()
```

DatabaseConnector

```python
connector = db_connector()
```

TMDBInterface:

```python
tmdb_interface = tmdb_interface()
```

## Migrations

### Resetting the Database (removing all data)

If you need to completely reset the database (removing all data):

```bash
docker-compose down
docker volume rm team18_mariadb_mm_data
docker-compose up -d
```

### Running Migrations

For database schema updates (such as adding new columns), create/ run standalone
migration scripts:

```bash
python scripts/migrations/add_profile_picture_column.py
```

#### Available Migrations

- `add_profile_picture_column.py`: Adds the profile_picture column to the users
  table

## Formatting

For formatting html, css and js files, to run the formatter, run:

```bash
npm run format
```

To check if the formatting is correct, run:

```bash
npm run format:check
```

If you not have the npm package installed, run:

```bash
npm install
```

## DEV MODE

Dev Mode is an environment variable set in .env file and is set to False by default. This simple setting disables the PWA functionality of the app by blocking the PWA requests and removes the PWA settings in the base header. This feature also changes the db connection from an MariaDB to a SQLite database. This allows the devs to just run the python app with eg. `flask run`or `python -m app.main` withouth having to run a mariadb container or just to run `docker compose up --build`, the app should now start instantly and implementing changes should be much faster.

To enable Dev Mode, set the `DEV_MODE` environment variable to `True` in the .env file.

```bash
DEV_MODE=True
```

And if not set, it defaults to False.


## Voting Specifications
1. Nomination of Movies

    Unlimited Nominations (Theoretical):
    In theory, there is no limit to the number of movies that can be suggested within a group.

    Recommended Limit:
    For practical reasons, it is advisable to set a maximum limit—for example, 20 movies per group.

    Nominations per User:
    Each user can nominate only one movie.

    Minimum and Maximum Number of Movies:

        Minimum: At least 4 movies must be nominated for each round.

            If there are fewer than 4 users in a group, the system will automatically add movies as suggestions to reach the minimum.

        Maximum: The number of nominated movies should not exceed 7, to ensure that the voting process remains efficient, especially in larger groups.

2. Voting Process

    Voting Rights:
    Each user may vote for every nominated movie.

    Point Allocation:

        Users assign points to each movie.

        The number of points available corresponds to the number of nominated movies.

        Example: If there are 3 movies, users can assign 1 point to one movie, 2 points to another, and 3 points to the third.

        General Rule: Points are distributed as [1, 2, 3, ..., n], where n is the total number of nominated movies.

3. Voting Anonymity and Results

    Anonymity:
    Users are not able to see how others have voted.

    Results Display:
    The results of the vote are only shown after all users have cast their votes.
