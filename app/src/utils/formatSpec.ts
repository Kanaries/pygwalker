import { parseChart } from '@kanaries/graphic-walker';
import { VegaliteMapper } from '@kanaries/graphic-walker/lib/vl2gw';

export default function FormatSpec(spec: any[], fields: any[]) {
    return spec.map((item, index) => {
        if (["config", "encodings", "visId"].every(key => item.hasOwnProperty(key))) {
            if (!item.layout) {
                const { layout, ...legacySpec } = item;
                const chart = parseChart(legacySpec);
                return { ...chart, layout: { ...chart.layout, renderer: 'vega-lite' } };
            }
            // Older specs can request SVG or folded measures without naming a renderer.
            if (item.layout.renderer == null && (item.layout.useSvg || item.config.folds?.length)) {
                return { ...item, layout: { ...item.layout, renderer: 'vega-lite' } };
            }
            return item;
        } else {
            const result = VegaliteMapper(item, fields, Math.random().toString(16).split(".").at(1)!, `Chart ${index+1}`);
            return { ...result, layout: { ...result.layout, renderer: 'vega-lite' } };
        }
    })
}
