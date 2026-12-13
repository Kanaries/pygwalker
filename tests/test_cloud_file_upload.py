import io
from unittest.mock import Mock, patch

import pytest

from pygwalker.services.cloud_service import CloudFunctionError, CloudService


@pytest.mark.parametrize(
    "upload_headers, status, expected_put_options, succeeds",
    [
        (None, 200, {}, True),
        (None, 503, {}, False),
        (
            {"if-none-match": "*"},
            200,
            {"headers": {"If-None-Match": "*"}, "allow_redirects": False},
            True,
        ),
        (
            {"If-None-Match": "*"},
            412,
            {"headers": {"If-None-Match": "*"}, "allow_redirects": False},
            False,
        ),
        ({"If-None-Match": "*", "Authorization": "unexpected"}, 200, None, False),
        ({"If-None-Match": "unexpected"}, 200, None, False),
    ],
)
def test_create_file_dataset_upload_ticket(
    upload_headers, status, expected_put_options, succeeds
):
    upload_url = "https://storage.example.invalid/file"
    ticket = {"datasetId": "dataset", "uploadUrl": upload_url}
    if upload_headers is not None:
        ticket["uploadHeaders"] = upload_headers

    content = b"example parquet payload"
    service = CloudService("test-key")
    service.session = Mock()
    service.session.post.return_value.json.return_value = {"data": ticket}

    with patch("pygwalker.services.cloud_service.requests.put") as put:
        put.return_value.status_code = status
        if succeeds:
            dataset_id = service.create_file_dataset(
                "sample", io.BytesIO(content), ["field"], is_public=False, kind="FILE"
            )
            assert dataset_id == "dataset"
        else:
            with pytest.raises(CloudFunctionError):
                service.create_file_dataset(
                    "sample", io.BytesIO(content), ["field"], is_public=False, kind="FILE"
                )

    if expected_put_options is None:
        put.assert_not_called()
    else:
        put.assert_called_once_with(upload_url, content, timeout=300, **expected_put_options)

    init_request, *callbacks = service.session.post.call_args_list
    assert init_request[1]["json"]["meta"]["size"] == len(content)
    expected_callback = {"datasetId": "dataset", "fidList": ["field"]}
    assert [callback[1]["json"] for callback in callbacks] == ([expected_callback] if succeeds else [])


@pytest.mark.parametrize("status", [204, 307, 412])
def test_chart_upload_requires_storage_success(status):
    service = CloudService("test-key")
    service._get_chart_by_name = Mock(return_value=None)
    service._create_chart = Mock()
    service._upload_dataset_callback = Mock()
    service._upload_file_dataset_meta = Mock(return_value={
        "datasetId": "dataset", "uploadUrl": "https://storage.example.invalid/file",
        "uploadHeaders": {"If-None-Match": "*"},
    })

    def create():
        service.create_cloud_graphic_walker(
            chart_name="sample", workspace_name="workspace",
            dataset_content=io.BytesIO(b"abc"), field_specs=[{"fid": "x"}],
        )

    with patch("pygwalker.services.cloud_service.requests.put") as put:
        put.return_value.status_code = status
        if status == 204:
            create()
            service._upload_dataset_callback.assert_called_once_with("dataset", ["x"])
            service._create_chart.assert_called_once()
        else:
            with pytest.raises(CloudFunctionError):
                create()
            service._upload_dataset_callback.assert_not_called()
            service._create_chart.assert_not_called()
        assert service._upload_file_dataset_meta.call_args[1]["file_size"] == 3
        put.assert_called_once_with(
            "https://storage.example.invalid/file", b"abc", timeout=300,
            headers={"If-None-Match": "*"}, allow_redirects=False,
        )
