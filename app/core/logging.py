import logging
import sys

from app.core.settings import settings


def setup_logging():
    log_level = logging.getLevelName(settings.LOG_LEVEL)
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )

    # Example filter for specific noisy loggers like sqlalchemy and uvicorn
    # logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    # logging.getLogger("uvicorn.access").setLevel(logging.INFO)

    return logging.getLogger(settings.PROJECT_NAME)


logger = setup_logging()
