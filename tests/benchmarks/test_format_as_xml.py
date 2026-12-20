from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

import pytest
from pydantic import BaseModel, Field

from pydantic_ai import format_as_xml

pytestmark = pytest.mark.benchmark


@dataclass
class DataclassRecord:
    label: str = field(metadata={'title': 'Label', 'description': 'Source & text'})
    values: list[int]


class ModelRecord(BaseModel):
    label: str = Field(title='Label', description='Source & text')
    values: list[int]


@pytest.fixture
def blockbuster_enabled() -> bool:
    return False


@pytest.fixture(params=[DataclassRecord, ModelRecord], ids=['dataclass', 'model'])
def record_type(request: pytest.FixtureRequest) -> type[DataclassRecord] | type[ModelRecord]:
    return request.param


@pytest.fixture(params=[False, True, 'once'], ids=['no-metadata', 'all-metadata', 'metadata-once'])
def field_info(request: pytest.FixtureRequest) -> Literal['once'] | bool:
    return request.param


@pytest.fixture(
    params=[
        pytest.param(256, id='256-records'),
        pytest.param(4096, id='4096-records', marks=pytest.mark.codspeed_only),
    ]
)
def xml_workload(
    request: pytest.FixtureRequest,
    record_type: type[DataclassRecord] | type[ModelRecord],
    field_info: Literal['once'] | bool,
) -> tuple[list[DataclassRecord | ModelRecord], str]:
    records: list[DataclassRecord | ModelRecord] = []
    elements: list[str] = []
    tag = record_type.__name__
    for i in range(request.param):
        records.append(record_type(label=f'sample <{i}> & "quoted"', values=[i, i + 1]))
        attributes = (
            ' title="Label" description="Source &amp; text"'
            if field_info is True or (field_info == 'once' and i == 0)
            else ''
        )
        elements.append(
            f'<{tag}><label{attributes}>sample &lt;{i}&gt; &amp; "quoted"</label>'
            f'<values><item>{i}</item><item>{i + 1}</item></values></{tag}>'
        )
    format_as_xml(records, root_tag='records', indent=None, include_field_info=field_info)
    return records, '<records>' + ''.join(elements) + '</records>'


def test_format_as_xml(
    xml_workload: tuple[list[DataclassRecord | ModelRecord], str], field_info: Literal['once'] | bool
) -> None:
    records, expected = xml_workload
    assert format_as_xml(records, root_tag='records', indent=None, include_field_info=field_info) == expected
