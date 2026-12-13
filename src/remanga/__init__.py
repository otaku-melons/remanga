import math
from collections.abc import Sequence
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Literal, override
from urllib.parse import urlparse

from dublib.web_requestor.config.authorization import Bearer

from melon.core.base.parser.enums import ContentType
from melon.core.base.source_operator import BaseSourceOperator
from melon.sdk.fetcher import Fetcher

from .models.attributes import AttributesResponseModel
from .modules.catalog import Catalog
from .settings.custom import CustomSettingsModel

if TYPE_CHECKING:
	from melon.core.base.formats.base_format.controller import BaseTitleController
	from melon.core.base.formats.base_format.data import BaseTitleData
	from melon.core.base.parser.components.images_downloader import (
		ImageDownloadingResult,
	)

class SourceOperator(BaseSourceOperator[CustomSettingsModel]):
	"""Source operator."""

	@property
	def catalog(self) -> Catalog:
		"""Titles catalog."""

		return self._catalog

	@property
	def fetcher(self) -> Fetcher:
		"""REST fetcher."""

		return self._fetcher

	def try_update_title_slug(self, title: "BaseTitleController[BaseTitleData]") -> bool | None:
		"""
		Try update title slug by search in catalog.

		Args:
			title (BaseTitleController[BaseTitleData]): Title controller.

		Returns:
			bool | None: `True` if slug updated, `None` if unable.
		"""

		if not title.load(title.data.slug):
			self.portals.printer.debug("Unable load title descriptive file by slug.")
			return

		if not title.data.id or not title.data.localized_name:
			self.portals.printer.debug("Unable update title slug: no localized name or ID undefined.")
			return

		results = self.catalog.search(title.data.localized_name)

		for result in results:
			if result.id == title.data.id:
				title.data.set_slug(result.dir)
				return True

		return False

	@override
	def _authorize(self):
		"""
		Выполняется после `_InitializeRequestor()` и обёрнут для отлова исключений `TokenExpiredError`.

		Используется для установки авторизации на основе заголовка _Authorization_.
		"""

		Token: str | None = self.settings.custom.token
		if not Token: return

		Authorizator = Bearer()
		Authorizator.set_token(Token)
		self.requestor.config.headers.authorization.set_authorization_method(Authorizator)

	def _collect_catalog(self, filters: str | None = None, pages: int | None = None) -> list[str]:
		"""
		Собирает список алиасов тайтлов по заданным параметрам.

		:param filters: Строка, описывающая параметры фильтрации.
		:type filters: str | None
		:param pages: Requested pages count.
		:type pages: int | None
		:return: Набор собранных алиасов.
		:rtype: list[str]
		"""

		Slugs = []
		IsCollected = False
		Page = 1
		MAX_CATALOG_PAGE = 999

		while not IsCollected:
			Response = self.requestor.get(f"https://{self.domain}/api/v2/search/catalog/?count=30&ordering=-score&page={Page}&{filters}")

			if Response.status_code == 200 and Response.json:
				PageContent = Response.json["results"]
				for Note in PageContent: Slugs.append(Note["dir"])

				self.portals.collect_progress_by_page(Page)
				if not PageContent or pages and Page == pages: IsCollected = True
				if Page == MAX_CATALOG_PAGE:
					self.portals.printer.warning("Last catalog page reached: 999.")
					IsCollected = True

				Page += 1

			else: self.portals.request_error(Response, "Unable to request catalog.")

		return Slugs

	@override
	def _collect_slugs(self, period: int | None = None, filters: str | None = None, pages: int | None = None) -> Sequence[str]:
		"""
		Collect slugs by parameters.

		Args:
			period (int | None): Period in hours.
			filters (str | None): Filters, specified by parser.
			pages (int | None, optional): Catalog pages count.

		Returns:
			Sequence[str]: Collected slugs.
		"""

		return self._collect_catalog(filters, pages) if not period else self._collect_updates(period, pages)

	def _collect_updates(self, period: int, pages: int | None = None) -> list[str]:
		"""
		Собирает алиасы тайтлов, обновлённых за указанный период времени (в часах).

		Часы округляются до суток в большую сторону.

		:param period: Количество часов до текущего момента, составляющее период получения данных.
		:type period: int
		:param pages: Количество запрашиваемых страниц.
		:type pages: int | None
		:raises Exception: Выбрасывается при невозможности запросить каталог.
		:return: Последовательность алиасов тайтлов.
		:rtype: list[str]
		:raises ParsingError: Выбрасывается при активации соответствующего аргумента.
		"""

		Slugs = []
		IsCollected = False
		Page = 1
		MAX_CATALOG_PAGE = 999
		Now: datetime = datetime.now()
		TargetDate: datetime = Now - timedelta(days = math.ceil(period / 24))
		NowString: str = Now.strftime("%Y-%m-%d")
		TargetDateString: str = TargetDate.strftime("%Y-%m-%d")

		while not IsCollected:
			Response = self.requestor.get(f"https://{self.domain}/api/v2/search/catalog/?count=30&last_chapter_uploaded_gte={TargetDateString}&last_chapter_uploaded_lte={NowString}&ordering=-score&page={Page}")

			if Response.status_code == 200 and Response.json:
				PageContent = Response.json["results"]
				for Note in PageContent: Slugs.append(Note["dir"])

				self.portals.collect_progress_by_page(Page)
				if not PageContent or pages and Page == pages: IsCollected = True
				if Page == MAX_CATALOG_PAGE:
					self.portals.printer.warning("Last catalog page reached: 999.")
					IsCollected = True

				Page += 1

			else: self.portals.request_error(Response, "Unable to request catalog.")

		return Slugs

	@override
	def _export_custom_settings_model(self) -> type[CustomSettingsModel]:
		"""
		Export custom parser settings [pydantic](https://github.com/pydantic/pydantic) model.

		Returns:
			type[CustomSettingsModel]: Custom parser settings model.
		"""

		return CustomSettingsModel

	@override
	def _export_domain(self) -> str:
		"""Export source domain."""

		return "remanga.org"

	@override
	def _get_content_type_by_slug(self, slug: str) -> ContentType:
		"""
		Get content type by title slug.

		Args:
			slug (str): Title slug.

		Returns:
			ContentType: Content type.
		"""

		return ContentType.Manga

	@override
	def _get_genres(self) -> "Sequence[str]":
		"""
		Get source genres.

		Returns:
			Sequence[str]: Source genres.
		"""

		return self._get_source_attributes("genres")

	def _get_source_attributes(self, query: Literal["categories", "genres"]) -> tuple[str, ...]:
		"""
		Get source attributes.

		Args:
			query (Literal["categories", "genres"]): Attributes query.

		Returns:
			tuple[str, ...]: Attributes.
		"""

		if not self.settings.custom.token:
			self.portals.printer.warning(f"Hidden {query} available only after authorization.")

		response: AttributesResponseModel = self.fetcher.get(
			url = f"https://{self.domain}/api/forms/titles/",
			params = {"get": query},
			model = AttributesResponseModel,
			error_message = f"Unable to request {query}.",
		)

		return tuple(item.name for item in response.content.items)

	@override
	def _get_tags(self) -> "Sequence[str]":
		"""
		Get source tags.

		Returns:
			Sequence[str]: Source tags.
		"""

		return self._get_source_attributes("categories")

	@override
	def _is_title_exists(self, slug: str) -> bool | None:
		"""
		Check is title exists.

		Args:
			slug (str): Title slug.

		Returns:
			bool | None: Title existing status or `None` if unable check.
		"""

		response = self.requestor.get(f"https://{self.domain}/api/v2/titles/{slug}/")

		if response.ok:
			return True

		# TODO: Slug can be changed, so check will be failed.

		return False

	@override
	def _post_init(self):
		"""Execute after instance initialization."""

		self._catalog: Catalog = Catalog(self)
		self._fetcher: Fetcher = Fetcher(self)

	@override
	def _temp_image(self, url: str, force_mode: bool = False) -> "ImageDownloadingResult":
		"""
		Download image into parser temporary directory.

		Args:
			url (str): Image URL.
			force_mode (bool): Condition: is image overwriting enabled.

		Returns:
			ImageDownloadingResult: Image downloading result.
		"""

		if urlparse(url).netloc in self.settings.custom.not_authorize_images_domains:
			self.images_downloader.requestor.config.headers.authorization.disable()

		try:
			return self.images_downloader.temp_image(url, force_mode = force_mode)

		finally:
			self.images_downloader.requestor.config.headers.authorization.enable()
