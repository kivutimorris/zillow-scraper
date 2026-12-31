"""Stage 5 isolated pipeline helper mapping profile sale_filters into URLs."""

from collections.abc import Mapping
from typing import Any

from filter.functions.state_contract import FilterStateConflictError
from filter.functions.url_state_adapter import (
    SearchQueryStateError,
    merge_fragments_into_url,
)
from filter.functions.validation import (
    FilterValidationError,
    validate_filter_fragment,
)
from filter.sale.amenities import build_amenities_fragment
from filter.sale.basement import build_basement_fragment
from filter.sale.beds_baths import build_beds_baths_fragment
from filter.sale.commute import build_commute_fragment
from filter.sale.listing_status import build_listing_status_fragment
from filter.sale.listing_type import build_listing_type_fragment
from filter.sale.monthly_payment import build_monthly_payment_fragment
from filter.sale.parking import build_parking_fragment
from filter.sale.price_reduction import build_price_reduction_fragment
from filter.sale.senior_55_plus import build_senior_55_plus_fragment
from filter.sale.single_story import build_single_story_fragment
from filter.sale.tours import build_tours_fragment
from filter.sale.views import build_views_fragment

SALE_FILTERS_KEY = "sale_filters"

__all__ = [
    "SALE_FILTERS_KEY",
    "FilterStateConflictError",
    "FilterValidationError",
    "SearchQueryStateError",
    "build_sale_filter_fragments",
    "apply_sale_filters_to_url",
]


def _section_mapping(
    sale_filters: Mapping[str, Any],
    section: str,
) -> Mapping[str, Any]:
    """Return a section mapping or an empty mapping when omitted or None."""
    raw = sale_filters.get(section)
    if raw is None:
        return {}
    if not isinstance(raw, Mapping):
        raise FilterValidationError(
            f"sale_filters['{section}'] must be a mapping or None."
        )
    return raw

def _basement_flag(section: Mapping[str, Any], key: str) -> bool:
    """Normalize omitted/None basement flags while rejecting invalid values."""
    value = section.get(key)

    if value is None:
        return False

    if not isinstance(value, bool):
        raise FilterValidationError(
            f"sale_filters['basement']['{key}'] must be a bool or None."
        )

    return value

def build_sale_filter_fragments(
    sale_filters: Mapping[str, Any],
) -> list[dict[str, Any]]:
    """Build and validate all 13 G8 Sale filter fragments from sale_filters."""
    if not isinstance(sale_filters, Mapping):
        raise FilterValidationError("sale_filters must be a mapping.")

    f01 = _section_mapping(sale_filters, "monthly_payment")
    f02 = _section_mapping(sale_filters, "beds_baths")
    f03_raw = sale_filters.get("listing_type")
    f04_raw = sale_filters.get("listing_status")
    f05 = _section_mapping(sale_filters, "tours")
    f06 = _section_mapping(sale_filters, "parking")
    f07 = _section_mapping(sale_filters, "basement")
    f08 = _section_mapping(sale_filters, "single_story")
    f09_raw = sale_filters.get("senior_55_plus")
    f10 = _section_mapping(sale_filters, "amenities")
    f11 = _section_mapping(sale_filters, "views")
    f12 = _section_mapping(sale_filters, "commute")
    f13 = _section_mapping(sale_filters, "price_reduction")

    if isinstance(f03_raw, Mapping) and "selections" in f03_raw:
        listing_type_selections = f03_raw.get("selections")
    else:
        listing_type_selections = f03_raw

    if isinstance(f04_raw, Mapping):
        listing_status_value = f04_raw.get("status")
    else:
        listing_status_value = f04_raw

    if isinstance(f09_raw, Mapping):
        senior_mode = f09_raw.get("mode")
    else:
        senior_mode = f09_raw

    raw_fragments = [
        build_monthly_payment_fragment(
            minimum=f01.get("minimum"),
            maximum=f01.get("maximum"),
        ),
        build_beds_baths_fragment(
            minimum_bedrooms=f02.get("minimum_bedrooms"),
            minimum_bathrooms=f02.get("minimum_bathrooms"),
        ),
        build_listing_type_fragment(selections=listing_type_selections),
        build_listing_status_fragment(status=listing_status_value),
        build_tours_fragment(
            open_house=f05.get("open_house"),
            tour_3d=f05.get("tour_3d"),
            showcase=f05.get("showcase"),
        ),
        build_parking_fragment(has_garage=f06.get("has_garage")),
        build_basement_fragment(
            has_basement=_basement_flag(f07, "has_basement"),
            finished=_basement_flag(f07, "finished"),
            unfinished=_basement_flag(f07, "unfinished"),
        ),
        build_single_story_fragment(
            single_story_only=f08.get("single_story_only"),
        ),
        build_senior_55_plus_fragment(mode=senior_mode),
        build_amenities_fragment(
            ac=f10.get("ac"),
            pool=f10.get("pool"),
            waterfront=f10.get("waterfront"),
        ),
        build_views_fragment(
            city=f11.get("city"),
            mountain=f11.get("mountain"),
            park=f11.get("park"),
            water=f11.get("water"),
        ),
        build_commute_fragment(
            destination=f12.get("destination"),
            mode=f12.get("mode", "driving"),
            time=f12.get("time", "now"),
            max_minutes=f12.get("max_minutes"),
        ),
        build_price_reduction_fragment(
            only_price_reduction=f13.get("only_price_reduction"),
        ),
    ]

    return [validate_filter_fragment(fragment) for fragment in raw_fragments]


def apply_sale_filters_to_url(
    url: str,
    filters: Mapping[str, Any] | None,
) -> str:
    """Apply G8 Sale filters to a URL when sale_filters is explicitly present."""
    if not isinstance(filters, Mapping) or SALE_FILTERS_KEY not in filters:
        return url

    sale_filters = filters[SALE_FILTERS_KEY]
    if not isinstance(sale_filters, Mapping):
        raise FilterValidationError("filters['sale_filters'] must be a mapping.")

    fragments = build_sale_filter_fragments(sale_filters)
    return merge_fragments_into_url(url, fragments)
