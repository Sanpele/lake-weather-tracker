"""The Feeds we read and save. Adding a lake starts by adding its Feed here."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Feed:
    # Environment Canada's code for the Feed, as in its URL
    code: str
    # The Feed's name, which is also the name of its Whole-lake Area
    name: str

    @property
    def url(self) -> str:
        return f"https://weather.gc.ca/rss/marine/{self.code}_e.xml"

    def is_whole_lake(self, area: str) -> bool:
        return area == self.name


LAKE_SUPERIOR = Feed("08500", "Lake Superior")

FEEDS: tuple[Feed, ...] = (LAKE_SUPERIOR,)
