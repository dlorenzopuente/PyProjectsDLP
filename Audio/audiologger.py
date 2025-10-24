import datetime as dt
import logging
import logging.config
import json
import pathlib
from typing import override

# A partir del video: https://www.youtube.com/watch?v=9L77QExPmI0

LOG_RECORD_BUILTIN_ATTRS = {
    "name", "msg", "args", "levelname", "levelno", "pathname", "filename",
    "module", "exc_info", "exc_text", "stack_info", "lineno", "funcName",
    "created", "msecs", "relativeCreated", "thread", "threadName", "taskName",
    "processName", "process", "message", "asctime"
}

class JSONFormatter(logging.Formatter):
    """Formateador de logs que produce salidas en formato JSON."""
    
    def __init__(self, *, fmt_keys: dict[str, str] | None = None) -> None:
        super().__init__()
        self.fmt_keys = fmt_keys or {}    
          
    @override
    def format(self, record: logging.LogRecord) -> str:
        message = self._prepare_log_dict(record)
        return json.dumps(message, default=str)
    
    def _prepare_log_dict(self, record: logging.LogRecord) -> dict:
        always_fields = {
            "message": record.getMessage(),
            "timestamp": dt.datetime.fromtimestamp(record.created, tz=dt.timezone.utc).isoformat(), 
        }
        if record.exc_info is not None:
            always_fields["exc_info"] = self.formatException(record.exc_info)
        if record.stack_info is not None:
            always_fields["stack_info"] = self.formatStack(record.stack_info)   
        
        message = {
            key: msg_val
            if (msg_val := always_fields.pop(val, None)) is not None
            else getattr(record, val)
            for key, val in self.fmt_keys.items()
        } 
        message.update(always_fields)
        
        for key, val in record.__dict__.items():
            if key not in LOG_RECORD_BUILTIN_ATTRS:
                message[key] = val
        return message
    
class NonErrorFilter(logging.Filter):
    """Filtro de logs para incluir solo mensajes de un nivel mínimo."""
    @override
    def filter(self, record: logging.LogRecord) -> bool:
        return record.levelno <= logging.INFO

class NonNumbaFilter(logging.Filter):
    """Filtro de logs para incluir solo mensajes de un nivel mínimo."""
    @override
    def filter(self, record: logging.LogRecord) -> bool:
        return "numba" not in record.name.lower()
    
def setup_logging(app_name: str) -> logging.Logger:
    config_file = pathlib.Path('PyProjectsDLP/Audio/logging_configs/logging_config.json')
    with open(config_file, 'r') as f:
        logging_config = json.load(f)   
    logging.config.dictConfig(logging_config)
    return logging.getLogger(app_name)