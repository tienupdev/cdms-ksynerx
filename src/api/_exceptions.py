from fastapi import HTTPException


class BadRequestException(HTTPException):
    def __init__(self, detail):
        super().__init__(status_code=400, detail=detail)


class NotFoundException(HTTPException):
    def __init__(self, detail):
        super().__init__(status_code=404, detail=detail)


class ConflictException(HTTPException):
    def __init__(self, detail):
        super().__init__(status_code=409, detail=detail)


class InternalServerException(HTTPException):
    def __init__(self, detail):
        super().__init__(status_code=500, detail=detail)


class ServiceUnavailableException(HTTPException):
    def __init__(self, detail):
        super().__init__(status_code=503, detail=detail)
