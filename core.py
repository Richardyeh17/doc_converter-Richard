import functools
import logging
import time
from abc import ABC, abstractmethod
from functools import reduce
from typing import Tuple, List, Dict, Any  
from exceptions import PipelineError, UnsupportedFormatError

logger = logging.getLogger("ConverterFramework")

class Converter(ABC):
    @abstractmethod
    def convert(self, input_data: str) -> str:
        pass

    @property
    @abstractmethod
    def supported_formats(self) -> Tuple[str, str]:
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

    def list_pairs(self) -> List[Tuple[str, str]]:
        return list(self._registry.keys())

    def clear(self):
        self._registry.clear()

def register(cls):
    registry = ConverterRegistry()
    instance = cls()
    registry.register_converter(instance)
    return cls

def logging_decorator(func):
    @functools.wraps(func)
    def wrapper(self, input_data: str, *args, **kwargs):
        start_time = time.time()
        classname = self.__class__.__name__
        inp_fmt, out_fmt = self.supported_formats
        
        logger.debug(f"[{classname}] Starting conversion ({inp_fmt} -> {out_fmt}). Input length: {len(input_data)}")
        
        result = func(self, input_data, *args, **kwargs)
        
        elapsed = time.time() - start_time
        logger.debug(f"[{classname}] Finished. Output length: {len(result)}. Elapsed: {elapsed:.4f}s")
        return result
    return wrapper

class Pipeline:
    def __init__(self, converters: List[Converter]):
        if not converters:
            raise PipelineError("Pipeline cannot be empty.")
        
        for i in range(len(converters) - 1):
            if converters[i].supported_formats[1] != converters[i+1].supported_formats[0]:
                msg = f"Format mismatch: {converters[i]} cannot flow into {converters[i+1]}"
                logger.error(msg)
                raise PipelineError(msg)
                
        self.converters = converters

    def run(self, input_data: str) -> str:
        return reduce(lambda data, conv: conv.convert(data), self.converters, input_data)

def resolve_chain(registry: ConverterRegistry, source_fmt: str, target_fmt: str) -> Pipeline:
    if source_fmt == target_fmt:
        raise PipelineError("Source and target formats are the same.")
        
    pairs = registry.list_pairs()
    
    queue = [(source_fmt, [])]
    visited = {source_fmt}
    
    while queue:
        current_fmt, path = queue.pop(0)
        
        if current_fmt == target_fmt:
            return Pipeline(path)
            
        for src, tgt in pairs:
            if src == current_fmt and tgt not in visited:
                visited.add(tgt)
                conv = registry.get_converter(src, tgt)
                queue.append((tgt, path + [conv]))
                
    msg = f"No conversion path found from '{source_fmt}' to '{target_fmt}'"
    logger.error(msg)
    raise UnsupportedFormatError(msg)

def convert(input_data: str, source_fmt: str, target_fmt: str) -> str:
    start_time = time.time()
    registry = ConverterRegistry()
    
    direct = registry.get_converter(source_fmt, target_fmt)
    if not direct:
        logger.warning(f"No direct converter from '{source_fmt}' to '{target_fmt}'. Falling back to multi-step pipeline.")
        
    logger.info(f"Resolving route from '{source_fmt}' to '{target_fmt}'...")
    pipeline = resolve_chain(registry, source_fmt, target_fmt)
    
    route_str = " -> ".join([c.supported_formats[0] for c in pipeline.converters] + [target_fmt])
    logger.info(f"Resolved pipeline route: {route_str}")
    
    result = pipeline.run(input_data)
    
    elapsed = time.time() - start_time
    logger.info(f"Conversion completed successfully in {elapsed:.4f}s")
    return result