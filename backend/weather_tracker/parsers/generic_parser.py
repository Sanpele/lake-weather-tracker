import logging
from abc import ABC, abstractmethod


class GenericParser(ABC):
    logger = logging.getLogger(__name__)

    @abstractmethod
    def parse(self, raw_data: dict) -> list:
        """Turn raw feed data into unsaved WeatherReports."""
