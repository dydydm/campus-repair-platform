class BusinessException(Exception):
    """可以直接展示给用户的业务异常。"""

    def __init__(self, message: str, code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
