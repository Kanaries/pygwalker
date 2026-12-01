from typing import Any, Dict, Optional

try:
    from duckdb import ParserException
except ModuleNotFoundError as exc:  # pragma: no cover - exercised in subprocess import tests.
    from pygwalker.utils.dependencies import raise_missing_duckdb

    raise_missing_duckdb(exc)

from pygwalker.services.preview_image import render_gw_chart_preview_html, render_gw_preview_html
from pygwalker.services.render import render_gwalker_html, render_gwalker_iframe
from pygwalker.utils.randoms import rand_str


class RenderManager:
    """Render walker iframe and preview HTML fragments."""

    def __init__(self, walker):
        self.walker = walker

    def get_render_iframe(
        self,
        props: Dict[str, Any],
        return_iframe: bool = True,
        iframe_width: Optional[str] = None,
        iframe_height: Optional[str] = None,
    ) -> str:
        html = render_gwalker_html(self.walker.gid, props)
        if return_iframe:
            return render_gwalker_iframe(
                self.walker.gid,
                html,
                iframe_width,
                iframe_height,
                self.walker.appearance,
            )
        return html

    def get_preview_html(self, manual: bool = False) -> str:
        if not self.walker.workflow_list:
            return ""
        images = {index: self._get_worksheet_image(spec) for index, spec in enumerate(self.walker.vis_spec)}
        datas = []
        for index, workflow in enumerate(self.walker.workflow_list):
            try:
                data = [] if images.get(index) else self.walker.data_parser.get_datas_by_payload(workflow)
                datas.append(data)
            except ParserException:
                datas.append([])
        return render_gw_preview_html(
            self.walker.vis_spec,
            datas,
            self.walker.theme_key,
            self.walker.gid if not manual else self.walker.gid + rand_str(),
            self.walker.appearance,
            images=images,
        )

    def _get_worksheet_image(self, spec: Dict[str, Any]) -> Optional[str]:
        if (spec.get("layout") or {}).get("renderer") != "native":
            return None
        config = spec.get("config", {})
        if config.get("coordSystem") == "geographic" or config.get("geoms", [])[:1] == ["table"]:
            return None
        chart = self.walker.spec_manager.chart_map.get(spec.get("name"))
        if chart and chart.single_chart.startswith("data:image/png;base64,"):
            return chart.single_chart
        return None

    def get_chart_preview_html(self, chart_name: str, title: str, desc: str) -> str:
        chart_index = self.walker.spec_manager.get_chart_index(chart_name)

        if chart_index < 0 or chart_index >= len(self.walker.workflow_list) or chart_index >= len(self.walker.vis_spec):
            return ""
        spec = self.walker.vis_spec[chart_index]
        image = self._get_worksheet_image(spec)
        data = [] if image else self.walker.data_parser.get_datas_by_payload(self.walker.workflow_list[chart_index])
        return render_gw_chart_preview_html(
            single_vis_spec=spec,
            data=data,
            theme_key=self.walker.theme_key,
            title=title,
            desc=desc,
            appearance=self.walker.appearance,
            image=image,
        )
