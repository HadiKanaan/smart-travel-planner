"""Structured JSON logs make multi-step agent and tool diagnostics queryable."""

import logging

import structlog


def configure_logging() -> None:
    """Set JSON logging once so every log line is machine-friendly in local and CI environments."""

    processors = [
        structlog.stdlib.filter_by_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.JSONRenderer(),
    ]

    logging.basicConfig(level=logging.INFO)
    structlog.configure(
        processors=processors,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """Provide named loggers for consistent event enrichment across modules."""

    return structlog.get_logger(name)
