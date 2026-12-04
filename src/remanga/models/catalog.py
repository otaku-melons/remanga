from pydantic import BaseModel

class SearchResultModel(BaseModel):
	"""Search result model."""

	id: int
	main_name: str
	dir: str

class SearchRootModel(BaseModel):
	"""Search root model."""

	results: tuple[SearchResultModel, ...]
