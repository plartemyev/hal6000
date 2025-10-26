import logging


def logger_init(logging_h: logging.Logger, level: int | str):
    """
    Initialize logging lib.
    """
    common_log_format = '%(asctime)s\t%(levelname)s\t[%(name)s:%(funcName)s] --- %(message)s'
    console_handler = logging.StreamHandler()
    console_formatter = logging.Formatter(
        fmt=common_log_format,
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    logging_h.handlers = [console_handler]
    logging_h.setLevel(level)
    logging_h.propagate = True


def strtobool(value: str) -> bool:
    """
    Convert common string variants to boolean.
    """
    value = value.lower()
    if value in ("y", "yes", "on", "1", "true", "t"):
        return True
    return False
