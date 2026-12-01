import { VegaliteMapper } from '@kanaries/graphic-walker/lib/vl2gw';

export default function Transform(str: string) {
    const params = JSON.parse(str);
    const chart = VegaliteMapper(params.vl, params.allFields, params.visId, params.name);
    return JSON.stringify({ ...chart, layout: { ...chart.layout, renderer: 'vega-lite' } });
}
