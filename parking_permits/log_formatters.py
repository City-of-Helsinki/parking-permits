import copy
from collections.abc import Mapping

from logger_extra.extras.gunicorn import JsonFormatter as LoggerExtraJsonFormatter


class GunicornAccessJsonFormatter(LoggerExtraJsonFormatter):
    def format(self, record):
        if not isinstance(record.args, Mapping):
            return super().format(record)

        formatter_record = copy.copy(record)
        formatter_args = copy.copy(record.args)
        formatter_args["{x-forwarded-for}o"] = formatter_args.get(
            "{x-forwarded-for}i", "-"
        )
        formatter_record.args = formatter_args
        return super().format(formatter_record)
