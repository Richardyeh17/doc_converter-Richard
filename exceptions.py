class ConverterError(Exception):
    pass

class UnsupportedFormatError(ConverterError):
    pass

class PipelineError(ConverterError):
    pass