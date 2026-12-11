"""Shared, validated query parameters."""

from typing import Annotated

from fastapi import Query

Latitude = Annotated[float, Query(ge=-90.0, le=90.0, description="Latitude in decimal degrees (WGS84)")]
Longitude = Annotated[float, Query(ge=-180.0, le=180.0, description="Longitude in decimal degrees (WGS84)")]
