def __init__(self, logger: Optional[ILogger] = None, base_path: Optional[str] = None):
    self.logger = logger
    self.base_path = base_path or os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    self.module_name = self.__class__.__name__

    # Если логгер не передан, создаем silent логгер
    if self.logger is None:
        from infrastructure.services.logging import LoggerFactory
        self.logger = LoggerFactory.create_logger(None)