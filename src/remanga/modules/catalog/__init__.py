from typing import TYPE_CHECKING

from ...models.catalog import SearchResultModel, SearchRootModel

if TYPE_CHECKING:
	from melon.sdk.fetcher import Fetcher

	from ... import SourceOperator

class Catalog:
	"""Titles catalog."""

	def __init__(self, source_operator: "SourceOperator"):
		"""
		Titles catalog.

		Args:
			source_operator (SourceOperator): Description.
		"""

		self.__source_operator: SourceOperator = source_operator

	def search(self, name: str) -> tuple[SearchResultModel, ...]:
		"""
		Search title in catalog by name.

		Args:
			name (str): Title name.

		Returns:
			tuple[SearchResultModel, ...]: Search results.
		"""

		params: dict[str, int | str] = {
			"count": 30,
			"ordering": "-score",
			"page": 1,
			"query": name,
		}

		result = self.fetcher.get(
			url = f"https://{self.source_operator.manifest.domain}/api/v2/search/",
			params = params,
			model = SearchRootModel,
			error_message = "Unable to perform search request.",
		)

		return result.results

	@property
	def fetcher(self) -> "Fetcher":
		"""REST fetcher."""

		return self.__source_operator.fetcher

	@property
	def source_operator(self) -> "SourceOperator":
		"""source operator."""

		return self.__source_operator

