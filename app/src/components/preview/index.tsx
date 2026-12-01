import React from "react";
import { observer } from "mobx-react-lite";
import { PureRenderer, IRow } from '@kanaries/graphic-walker';
import type { IChart, IDarkMode, IThemeKey } from '@kanaries/graphic-walker/interfaces';

import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
// @ts-ignore
import style from '@/index.css?inline'

interface IPrecomputedChart {
    visSpec: IChart;
    data: IRow[];
    image?: string;
}

interface IPreviewProps {
    gid: string;
    themeKey: string;
    dark: IDarkMode;
    charts: IPrecomputedChart[];
}

function PrecomputedChart({ visSpec, data, image, themeKey, dark }: IPrecomputedChart & { themeKey: string; dark: IDarkMode }) {
    if (image) {
        return <img src={image} alt={visSpec.name} style={{ maxWidth: '100%' }} />;
    }
    // Preview data only contains the results of the classic workflow. Worksheet
    // requests its own groupings and column aliases from the computation service.
    const layout = visSpec.layout ?? visSpec.config;
    if (layout.renderer === 'native' && visSpec.config.coordSystem !== 'geographic' && visSpec.config.geoms[0] !== 'table') {
        return <p role="status">Open this chart in PyGWalker to render the Worksheet.</p>;
    }
    return (
        <PureRenderer
            vizThemeConfig={themeKey as IThemeKey}
            name={visSpec.name}
            visualConfig={visSpec.config}
            visualLayout={{ ...layout, renderer: layout.renderer ?? 'vega-lite' }}
            visualState={visSpec.encodings}
            type="remote"
            computation={async () => data}
            appearance={dark}
        />
    );
}

const Preview: React.FC<IPreviewProps> = observer((props) => {
    const { charts, themeKey } = props;

    return (
        <React.StrictMode>
            <div className="bg-background text-foreground">
                <style>{style}</style>
                <Tabs defaultValue="0" className="w-full">
                    <div className="overflow-x-auto max-w-full">
                        <TabsList>
                            {charts.map((chart, index) => {
                                return <TabsTrigger key={index} value={index.toString()}>{chart.visSpec.name}</TabsTrigger>
                            })}
                        </TabsList>
                    </div>
                    {charts.map((chart, index) => {
                        return <TabsContent key={index} value={index.toString()}>
                            <PrecomputedChart {...chart} themeKey={themeKey} dark={props.dark} />
                        </TabsContent>
                    })}
                </Tabs>
            </div>
        </React.StrictMode>
    );
});

interface IChartPreviewProps extends IPrecomputedChart {
    themeKey: string;
    dark: IDarkMode;
    title: string;
    desc: string;
}

const ChartPreview: React.FC<IChartPreviewProps> = observer((props) => {

    return (
        <React.StrictMode>
            <div>
                <h1 style={{marginTop: "1rem", color: "#333", fontSize: "1.1rem", marginBottom: "0.5rem", paddingInlineStart: "1rem"}}>{ props.title }</h1>
                <p style={{color: "#666", fontWeight: 300, paddingInlineStart: "1rem"}}>{ props.desc }</p>
                <PrecomputedChart {...props} />
            </div>
        </React.StrictMode>
    );
});


export {
    Preview,
    ChartPreview,
};

export type {
    IPreviewProps,
    IChartPreviewProps
}
