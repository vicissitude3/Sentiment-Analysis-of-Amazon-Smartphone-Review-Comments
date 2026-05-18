from pydantic import BaseModel, ConfigDict


class PhoneListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    phone_id: int | None
    brand: str
    model: str
    image_url: str | None
    price: float | None
    total_score: float | None
    review_count: int
    cpu: str | None
    ram: str | None


class PhoneDetailResponse(PhoneListItem):
    battery: str | None
    screen_size: str | None
    screen_resolution: str | None
    front_camera: str | None
    rear_camera: str | None
    price_performance_score: float | None = None
    performance_score: float | None = None
    battery_score: float | None = None
    appearance_score: float | None = None
    camera_score: float | None = None


class PhoneCommentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    score: float | None
    comment_time: str | None
    purchase_time: str | None
    purchase_location: str | None
    purchase_price: float | None
    pros: str
    cons: str
    content: str


class PhoneListResponse(BaseModel):
    items: list[PhoneListItem]
    total: int
    page: int
    page_size: int


class FilterOptionsResponse(BaseModel):
    brands: list[str]
    rams: list[str]
