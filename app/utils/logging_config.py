import sys
from loguru import logger


def setup_logging(console_level="DEBUG", file_level="DEBUG", app_name="app"):
    """
    Configures Loguru for console and file logging.

    Args:
        console_level (str): The level for console logging.
        file_level (str): The level for file logging.
        app_name (str): The name of the application.

    Returns:
        logger: The Loguru logger instance.
    """
    # Remove previous handlers
    logger.remove()

    # Console logging sink
    logger.add(
        sys.stderr,
        level=console_level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
        "<level>{message}</level>",
        colorize=True,
    )

    # File logging sink
    logger.add(
        f"logs/{app_name}_{{time:YYYYMMDD}}.log",
        level=file_level,
        rotation="12:00",  # New file is created each day at noon
        retention="10 days",  # Cleanup after 10 days
        compression="zip",  # Compress old logs
        format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name}:{function}:{line} - {message}",
        enqueue=True,  # for async/ threaded safe logging
        # Display the entire stack trace
        backtrace=True,
        # TODO: Set diagnose to False in production
        # includes variables values in exception tracebacks
        # -> can leak sensitive data
        diagnose=True,
    )

    return logger


if __name__ == "__main__":
    setup_logging(app_name="test")

    logger.info("Information")
    logger.debug("Debug")
    logger.warning("Warning")
    logger.error("Error")
    logger.critical("Critical")
    logger.success("Success")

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

    logger_example(0)
    logger_example(1)
