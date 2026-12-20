from weather_tracker.models import Bulletin
from weather_tracker.parsers.generic_parser import GenericParser


class MarineXmlHistoricalParser(GenericParser):
    def parse(self, raw_data: dict) -> list[Bulletin]:

        bulletins = self.parse_file(raw_data)

        return bulletins

    def parse_file(self, raw_data: dict) -> list[Bulletin]:
        marine_data = raw_data.get("marineData")

        # determine type, filter to only lake superior east/west?
        _sub_region = marine_data["area"]["@subRegion"]

        bulletins: list[Bulletin] = []

        return bulletins
