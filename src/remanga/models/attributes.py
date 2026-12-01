from pydantic import AliasChoices, BaseModel, Field

class AttributeModel(BaseModel):
	"""Attribute model."""

	id: int
	name: str
	description: str
	dir: str

class AttributesModel(BaseModel):
	"""Attributes model."""

	items: tuple[AttributeModel, ...] = Field(
        validation_alias = AliasChoices("categories", "genres"),
    )

class AttributesResponseModel(BaseModel):
	"""Attributes content model."""

	msg: str
	content: AttributesModel
