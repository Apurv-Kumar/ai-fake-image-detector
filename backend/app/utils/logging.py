import logging
import sys

def setup_logging(debug: bool = False) -> logging.Logger:
    """
    Configure application logging.

    Args:
        debug: Enable debug level logging

    Returns:
        Configured logger instance
    """
    level = logging.DEBUG if debug else logging.INFO

    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )

    logger = logging.getLogger("ai_detector")
    logger.setLevel(level)

    return logger


def get_logger(name: str = "ai_detector") -> logging.Logger:
    """Get a logger instance."""
    return logging.getLogger(name)
