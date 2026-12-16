class DomainError(Exception): pass
class ValidationError(DomainError):
    def __init__(self,message,field=None):
        self.field=field
        super().__init__(message)
class NotFoundError(DomainError): pass
class ConflictError(DomainError): pass
class ExternalServiceError(DomainError): pass
