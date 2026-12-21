# Examples
This folder contains example implementations of Pygwalker across different interfaces.

- [`component_demo.ipynb`](component_demo.ipynb): Creating various visualizations using Pygwalker's core components
- [`dash_demo.py`](dash_demo.py): Integration of Pygwalker with Dash framework
- [`gradio_demo.py`](gradio_demo.py): Using Pygwalker within Gradio applications
- [`html_demo.py`](html_demo.py): Generating standalone HTML outputs with Pygwalker
- [`jupyter_demo.ipynb`](jupyter_demo.ipynb): Basic Pygwalker usage in Jupyter environments
- [`marimo_demo.py`](marimo_demo.py): Interactive data exploration using Pygwalker in Marimo notebooks
- [`streamlit_demo.py`](streamlit_demo.py): Embedding Pygwalker visualizations in Streamlit apps
- [`reflex_demo.py`](reflex_demo.py): Example of using Pygwalker in a Reflex application
- [`web_server_demo.py`](web_server_demo.py): Setting up Pygwalker with a web server

## Running examples
Each example includes its own set of requirements and setup instructions within the file. Make sure you have Pygwalker installed:
```shell
pip install pygwalker
```

Additional dependencies may be required based on the specific interface you're using (e.g., streamlit, dash, gradio).
For the Reflex demo, install the optional Reflex plugin:
```shell
pip install "pygwalker[reflex]"
```

## Keep leading zeros in CSV identifiers

Download the [three-row site CSV](https://spreadsheettoapp.ai/examples/csv-identifier-check.csv)
as `csv-identifier-check.csv`. Its fictional sites use `001`, `1`, and `010`
as three distinct identifiers. With the default `read_csv` call, pandas loads
all three rows but infers two distinct numeric IDs (`1` and `10`).

Read the identifier column as text before passing the data to PyGWalker. A
nominal field specification then exposes the ID as a dimension. Setting the
field specification after a numeric import cannot restore leading zeros.

```python
from pathlib import Path

import pandas as pd
import pygwalker as pyg
from pygwalker.data_parsers.base import FieldSpec

df = pd.read_csv("csv-identifier-check.csv", dtype={"ExternalID": "string"})
html = pyg.to_html(
    df,
    default_tab="data",
    field_specs=[
        FieldSpec(fname="ExternalID", semantic_type="nominal", analytic_type="dimension")
    ],
)
Path("site-identifiers.html").write_text(html, encoding="utf-8")
```

Open `site-identifiers.html` in a browser. The data tab shows `001` for North
workshop, `1` for East branch, and `010` for West depot.
