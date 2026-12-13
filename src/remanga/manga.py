from typing import TYPE_CHECKING, override

from melon.core.base.formats.base_format.branch import Branch
from melon.core.base.formats.manga.chapter import Chapter
from melon.core.base.formats.manga.enums import Type
from melon.core.base.parser.presets import BaseMangaParser
from melon.core.base.parser.structs import OK, AmendResult
from melon.core.base.structs.image import ImageData, ImageType

from .modules.core import ParserCore
from .modules.exmanga import ExManga
from .modules.functions import MergeLists

if TYPE_CHECKING:
	from . import SourceOperator as SourceOperator
	from .settings.custom import CustomSettingsModel as CustomSettingsModel

class Parser(BaseMangaParser["SourceOperator", "CustomSettingsModel"]):
	"""Parser."""

	@property
	def core(self) -> ParserCore:
		"""Content type independent parser core."""

		return self.__core

	@property
	def exmanga(self) -> ExManga | None:
		"""ExManga slides receiver."""

		return self.__exmanga

	@override
	def _amend(self, branch: Branch, chapter: Chapter) -> AmendResult | None:
		"""
		Amend chapter content.

		Args:
			branch (Branch): Branch.
			chapter (Any): Chapter

		Returns:
			AmendResult | None: Amend result or `None` if success (result will be automatically created based on chapter content).
		"""

		slides: tuple[ImageData, ...] = self.__get_slides(chapter)
		result: AmendResult | None = None

		if slides:
			first_slide_link: str = slides[0].link

			if self.exmanga and self.exmanga.domain in first_slide_link:
				result = OK("Received from ExManga.")

			chapter.set_slides(slides)

		return result

	@override
	def _parse(self):
		"""Parse title data without chapters content."""

		data: dict = self.core.parse_main_data()

		self.__get_title_type(data)

	@override
	def _post_init(self):
		"""Execute after instance initialization."""

		self.__core: ParserCore = ParserCore(self, Chapter)
		self.__exmanga: ExManga | None = ExManga(self.source_operator) if self.settings.custom.exmanga.email and self.settings.custom.exmanga.password else None

	def __get_slides(self, chapter: Chapter) -> tuple[ImageData, ...]:
		"""
		Get chapter slides.

		Args:
			chapter (Chapter): Chapter.

		Returns:
			tuple[ImageData, ...]: Chapters slides data.
		"""

		slides: list[ImageData] = []
		response = self.requestor.get(f"https://{self.source_operator.domain}/api/v2/titles/chapters/{chapter.id}/")

		if not response.ok or not response.json:
			self.portals.request_error(response, "Unable to request chapter content.")

		data: dict = response.json
		slides_data: list[dict] = MergeLists(data["pages"])

		if not slides_data:
			slides = self.__try_get_chapter_from_exmanga(chapter.id)

			if slides:
				return tuple(slides)

			return ()

		for slide_data in slides_data:
			link: str = slide_data["link"]
			width, height = slide_data["width"], slide_data["height"]
			buffer = ImageData(link, ImageType.Slide)
			buffer.create_resolution(width, height)
			slides.append(buffer)

		return tuple(slides)

	def __get_title_type(self, data: dict):
		"""
		Get title type.

		Args:
			data (dict): Title data.
		"""

		determinations: dict[str, Type] = {
			"Манга": Type.manga,
			"Манхва": Type.manhwa,
			"Маньхуа": Type.manhua,
			"Рукомикс": Type.russian_comic,
			"Западный комикс": Type.western_comic,
			"Индонезийский комикс": Type.indonesian_comic,
		}

		type_value: str = data["type"]["name"]

		if type_value in determinations:
			title_type: Type = determinations[type_value]
			self.title.data.set_title_type(title_type)

	def __try_get_chapter_from_exmanga(self, chapter_id: int) -> list[ImageData]:
		"""
		Try to get chapter slides from ExManga if extension enabled.

		Args:
			chapter_id (int): Chapter ID.

		Returns:
			list[ImageData]: Slides data.
		"""

		if not self.exmanga:
			return []

		slides: list[ImageData] = self.exmanga.get_slides_data(chapter_id)

		if not slides:
			return slides

		filtered_slides: list[ImageData] = []

		for index in range(len(slides)):
			slide: ImageData = slides[index]
			result = self.exmanga.download_slide(self.title, chapter_id, slide)

			if result.filtered_by:
				filtered_slides.append(slide)

		for slide in filtered_slides:
			slides.remove(slide)

		return slides
