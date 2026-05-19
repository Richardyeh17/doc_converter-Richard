import functools
import logging
from abc import ABC, abstractmethod
from exceptions import PipelineError

logger = logging.getLogger("ConverterFramework")

class Converter(ABC):
    @abstractmethod
    def convert(self, input_data: str) -> str:
        pass

    @property
    @abstractmethod
    def supported_formats(self) -> tuple[str, str]:
        """返回 (input_format, output_format) 序對"""
        pass

    def __repr__(self) -> str:
        inp, out = self.supported_formats
        return f"{self.__class__.__name__}({inp} -> {out})"

    def __eq__(self, friend) -> bool:
        if not isinstance(friend, Converter):
            return False
        return self.supported_formats == friend.supported_formats

class ConverterRegistry:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls, *args, **kwargs)
            cls._instance._registry = {}
        return cls._instance

    def register_converter(self, converter_instance: Converter):
        pair = converter_instance.supported_formats
        self._registry[pair] = converter_instance
        logger.debug(f"Registered converter: {converter_instance}")

    def get_converter(self, source_fmt: str, target_fmt: str) -> Converter:
        return self._registry.get((source_fmt, target_fmt))

    def list_pairs(self) -> list[tuple[str, str]]:
        return list(self._registry.keys())

    def clear(self):
        self._registry.clear()

def register(cls):
    registry = ConverterRegistry()
    instance = cls()
    registry.register_converter(instance)
    return cls