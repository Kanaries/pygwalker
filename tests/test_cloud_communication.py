import json
from types import SimpleNamespace

import pytest

from pygwalker import __version__
from pygwalker.communications.protocol import (
    AskSpecRequest,
    ChatChartRequest,
    UploadCloudChartRequest,
    UploadCloudDashboardRequest,
    UploadSpecToCloudRequest,
)
from pygwalker.services import config
from pygwalker.services.cloud_communication import CloudCommunicationService
from pygwalker.services.cloud_service import CloudService
from pygwalker.services.global_var import GlobalVarManager


@pytest.mark.parametrize("fail_write", [False, True])
def test_spec_upload_uses_one_time_client(monkeypatch, tmp_path, fail_write):
    config_path = tmp_path / "config.json"
    config_path.write_text("{}")
    monkeypatch.setattr(config, "CONFIG_PATH", str(config_path))
    monkeypatch.setattr(GlobalVarManager, "kanaries_api_key", "default")
    client = CloudService("walker")
    walker = SimpleNamespace(
        spec_manager=SimpleNamespace(build_spec_obj=lambda version: {"version": version, "config": []}),
        cloud_service=client,
    )
    writes = []

    def user_info(service):
        assert service.session.kanaries_api_key == "temporary"
        return {"workspaceName": "workspace"}

    def write(service, path, data):
        writes.append((service.session.kanaries_api_key, path, json.loads(data)))
        if fail_write:
            raise RuntimeError("write failed")

    monkeypatch.setattr(CloudService, "get_kanaries_user_info", user_info)
    monkeypatch.setattr(CloudService, "write_config_to_cloud", write)
    service = CloudCommunicationService(walker)
    request = UploadSpecToCloudRequest(fileName="chart.json", newToken="temporary")
    if fail_write:
        with pytest.raises(RuntimeError, match="write failed"):
            service.upload_spec_to_cloud(request)
    else:
        assert service.upload_spec_to_cloud(request) == {"specFilePath": "workspace/chart.json"}

    assert writes == [("temporary", "workspace/chart.json", {"version": __version__, "config": []})]
    assert walker.cloud_service is client
    assert client.session.kanaries_api_key == "walker"
    assert GlobalVarManager.kanaries_api_key == "default"
    assert config_path.read_text() == "{}"


def test_cloud_communication_uses_custom_text_callbacks():
    ask_calls = []
    chat_calls = []
    walker = SimpleNamespace(
        other_props={
            "custom_ask_callback": lambda metas, query: ask_calls.append((metas, query)) or {"chart": "bar"},
            "custom_chat_callback": lambda metas, chats: chat_calls.append((metas, chats)) or {"chart": "line"},
        },
        cloud_service=SimpleNamespace(),
    )
    service = CloudCommunicationService(walker)

    ask_response = service.get_spec_by_text(AskSpecRequest(metas=[{"fid": "city"}], query="show city"))
    chat_response = service.get_chart_by_chats(
        ChatChartRequest(metas=[{"fid": "city"}], chats=[{"role": "user", "content": "show city"}])
    )

    assert ask_response == {"data": {"chart": "bar"}}
    assert chat_response == {"data": {"chart": "line"}}
    assert ask_calls == [([{"fid": "city"}], "show city")]
    assert chat_calls == [([{"fid": "city"}], [{"role": "user", "content": "show city"}])]


def test_cloud_communication_uploads_chart_and_dashboard():
    upload_chart_calls = []
    upload_dashboard_calls = []
    walker = SimpleNamespace(
        data_parser=object(),
        appearance="light",
        cloud_service=SimpleNamespace(
            upload_cloud_chart=lambda **kwargs: (
                upload_chart_calls.append(kwargs) or {"chart_id": "chart-id", "dataset_id": "dataset-id"}
            ),
            upload_cloud_dashboard=lambda **kwargs: (
                upload_dashboard_calls.append(kwargs) or {"dashboard_id": "dashboard-id", "dataset_id": "dataset-id"}
            ),
        ),
    )
    service = CloudCommunicationService(walker)

    chart_response = service.upload_to_cloud_charts(
        UploadCloudChartRequest(
            chartName="Chart",
            datasetName="Dataset",
            isPublic=True,
            visSpec=[{"name": "Chart"}],
            workflow=[{"type": "view"}],
        )
    )
    dashboard_response = service.upload_to_cloud_dashboard(
        UploadCloudDashboardRequest(
            chartName="Dashboard",
            datasetName="Dataset",
            isPublic=False,
            isCreateDashboard=True,
            visSpec=[{"name": "Chart"}],
            workflowList=[[{"type": "view"}]],
        )
    )

    assert chart_response == {"chartId": "chart-id", "datasetId": "dataset-id"}
    assert dashboard_response == {"dashboardId": "dashboard-id", "datasetId": "dataset-id"}
    assert upload_chart_calls == [
        {
            "data_parser": walker.data_parser,
            "chart_name": "Chart",
            "dataset_name": "Dataset",
            "workflow": [{"type": "view"}],
            "spec_list": [{"name": "Chart"}],
            "is_public": True,
        }
    ]
    assert upload_dashboard_calls == [
        {
            "data_parser": walker.data_parser,
            "dashboard_name": "Dashboard",
            "dataset_name": "Dataset",
            "workflow_list": [[{"type": "view"}]],
            "spec_list": [{"name": "Chart"}],
            "is_public": False,
            "create_dashboard_flag": True,
            "appearance": "light",
        }
    ]
