[English](../README.md) | [Español](./README.es.md) | [Français](./README.fr.md) | [Deutsch](./README.de.md) | [中文](./README.zh.md) | [Türkçe](./README.tr.md) | [日本語](./README.ja.md) | [한국어](./README.ko.md) | [Русский](./README.ru.md)

> إذا كانت العربية لغتك الأم، فنرحب بمساعدتك في إبقاء هذه الترجمة محدثة. يمكنك فتح طلب سحب (PR) [من هنا](https://github.com/Kanaries/pygwalker/pulls).

> [!IMPORTANT]
> This translation is community-maintained and may lag behind the [English README](../README.md). Treat the English README as the source of truth for API reference, installation, and development instructions.

<p align="center"><a href="https://github.com/Kanaries/pygwalker"><img width=100% alt="" src="https://github.com/user-attachments/assets/f90db669-6e5a-45d3-942e-547c9d0471c9" /></a></p>

<h2 align="center">PyGWalker: مكتبة Python لتحليل البيانات الاستكشافي مع التمثيل البياني</h2>

<p align="center">
    <a href="https://arxiv.org/abs/2406.11637">
      <img src="https://img.shields.io/badge/arXiv-2406.11637-b31b1b.svg" height="18" align="center">
    </a>
    <a href="https://badge.fury.io/py/pygwalker">
        <img src="https://badge.fury.io/py/pygwalker.svg" alt="إصدار PyPI" height="18" align="center" />
    </a>
    <a href="https://mybinder.org/v2/gh/Kanaries/pygwalker/main">
      <img src="https://mybinder.org/badge_logo.svg" alt="binder" height="18" align="center" />
    </a>
    <a href="https://pypi.org/project/pygwalker">
      <img src="https://img.shields.io/pypi/dm/pygwalker" alt="تنزيلات PyPI" height="18" align="center" />
    </a>
    <a href="https://anaconda.org/conda-forge/pygwalker"> <img src="https://anaconda.org/conda-forge/pygwalker/badges/version.svg" alt="conda-forge" height="18" align="center" /> </a>
</p>

<p align="center">
    <a href="https://discord.gg/Z4ngFWXz2U">
      <img alt="رابط دعوة Discord" src="https://dcbadge.vercel.app/api/server/Z4ngFWXz2U?style=flat" align="center" />
    </a>
    <a href='https://twitter.com/intent/follow?original_referer=https%3A%2F%2Fpublish.twitter.com%2F&ref_src=twsrc%5Etfw&screen_name=kanaries_data&tw_p=followbutton'>
        <img alt="متابعة على Twitter" src="https://img.shields.io/twitter/follow/kanaries_data?style=social" alt='Twitter' align="center" />
    </a>
    <a href="https://kanaries-community.slack.com/join/shared_invite/zt-20kpp56wl-ke9S0MxTcNQjUhKf6SOfvQ#/shared-invite/email">
      <img src="https://img.shields.io/badge/Slack-green?style=flat-square&logo=slack&logoColor=white" alt="انضم إلى Kanaries على Slack" align="center" />
    </a> 
</p>

يمكن لـ [**PyGWalker**](https://github.com/Kanaries/pygwalker) أن يبسّط سير عمل تحليل البيانات وتمثيلها بيانيًا (visualization) في Jupyter Notebook، بتحويل إطار بيانات pandas (dataframe) إلى واجهة مستخدم تفاعلية للاستكشاف البصري.

اسم **PyGWalker** (يُنطق "Pig Walker" على سبيل الدعابة) اختصار لـ "**Py**thon binding of **G**raphic **Walker**". يدمج Jupyter Notebook مع [Graphic Walker](https://github.com/Kanaries/graphic-walker)، وهو بديل مفتوح المصدر لـ Tableau. ويتيح لعلماء البيانات تمثيل البيانات بيانيًا وتنظيفها والتعليق عليها عبر عمليات سحب وإفلات بسيطة، بل وحتى عبر استعلامات باللغة الطبيعية.
     

https://github.com/Kanaries/pygwalker/assets/22167673/2b940e11-cf8b-4cde-b7f6-190fb10ee44b

> [!TIP]
> إذا كنت ترغب في الحصول على ميزات ذكاء اصطناعي أكثر، فقد بنينا أيضًا [runcell](https://runcell.dev)، وهو وكيل كود ذكي في Jupyter يفهم كودك/بياناتك/خلاياك ويولّد الكود، وينفذ الخلايا، ويتخذ الإجراءات نيابةً عنك. يمكن استخدامه في jupyter lab عبر `pip install runcell`



https://github.com/user-attachments/assets/9ec64252-864d-4bd1-8755-83f9b0396d38




زُر [Google Colab](https://colab.research.google.com/drive/171QUQeq-uTLgSj1u-P9DQig7Md1kpXQ2?usp=sharing)، [Kaggle Code](https://www.kaggle.com/code/lxy21495892/airbnb-eda-pygwalker-demo) أو [Graphic Walker Online Demo](https://graphic-walker.kanaries.net/) لتجربته!

> إذا كنت تفضل استخدام R، اطّلع على [GWalkR](https://github.com/Kanaries/GWalkR)، وهو غلاف (wrapper) بلغة R لـ Graphic Walker.
> إذا كنت تفضل تطبيق سطح مكتب يمكن استخدامه دون اتصال وبدون أي برمجة، اطّلع على [PyGWalker Desktop](https://kanaries.net/download?utm_source=pygwalker_github&utm_content=tip).


# الميزات
تُعد PyGWalker مكتبة Python تبسّط سير عمل تحليل البيانات وتمثيلها بيانيًا بتحويل البيانات الجدولية في pandas و polars و pyarrow إلى واجهات بصرية تفاعلية.
تقدم مجموعة متنوعة من الميزات التي تجعلها أداة قوية لاستكشاف البيانات:
- ##### استكشاف البيانات التفاعلي:
    - واجهة سحب وإفلات لإنشاء التمثيلات البيانية بسهولة.   
    - تحديثات فورية عند إجراء تغييرات على التمثيل البياني.
    - القدرة على التكبير، والتحريك، وتصفية البيانات.   
- ##### تنظيف البيانات والتحويل:
    - أدوات تنظيف بيانات مرئية لتحديد وإزالة القيم الشاذة أو التناقضات.   
    - القدرة على إنشاء متغيرات وميزات جديدة بناءً على البيانات الموجودة.   
- ##### قدرات متقدمة في التمثيل البياني:
    - دعم أنواع مختلفة من الرسوم البيانية (الأعمدة، والخطوط، والتشتت، وغيرها). 
    - خيارات تخصيص للألوان، والتسميات، والعناصر البصرية الأخرى.   
    - ميزات تفاعلية مثل التلميحات (tooltips) والتعمق في التفاصيل (drill-down).   
- ##### التكامل مع Jupyter Notebooks:
    - تكامل سلس مع Jupyter Notebooks يحافظ على انسيابية سير العمل.   
- ##### مفتوح المصدر ومجاني:
    - متاح مجانًا ويسمح بالتخصيص والتوسعة.

# البدء
> راجع درسنا التعليمي بالفيديو حول استخدام pygwalker، و pygwalker + streamlit، و pygwalker + snowflake، [كيف تستكشف البيانات باستخدام PyGWalker في Python
](https://youtu.be/rprn79wfB9E?si=lAsJn1cAQnb-EklD)

| [تشغيل في Kaggle](https://www.kaggle.com/code/lxy21495892/airbnb-eda-pygwalker-demo) | [تشغيل في Colab](https://colab.research.google.com/drive/171QUQeq-uTLgSj1u-P9DQig7Md1kpXQ2?usp=sharing) |
|--------------------------------------------------------------|--------------------------------------------------------|
| [![كود Kaggle](https://docs-us.oss-us-west-1.aliyuncs.com/img/pygwalker/kaggle.png)](https://www.kaggle.com/code/lxy21495892/airbnb-eda-pygwalker-demo) | [![Google Colab](https://docs-us.oss-us-west-1.aliyuncs.com/img/pygwalker/colab.png)](https://colab.research.google.com/drive/171QUQeq-uTLgSj1u-P9DQig7Md1kpXQ2?usp=sharing) |

## إعداد pygwalker

قبل استخدام pygwalker، تأكد من تثبيت الحزم عبر سطر الأوامر باستخدام pip أو conda.

### pip

```bash
pip install pygwalker
```
> **ملاحظة**
> 
> للتجربة المبكرة، يمكنك التثبيت باستخدام `pip install pygwalker --upgrade` لتبقى على أحدث إصدار، أو حتى `pip install pygwalker --upgrade --pre` للحصول على أحدث الميزات وإصلاحات الأخطاء.

### Conda-forge
```bash
conda install -c conda-forge pygwalker
```
أو
```bash
mamba install -c conda-forge pygwalker
```
راجع [conda-forge feedstock](https://github.com/conda-forge/pygwalker-feedstock) للحصول على مزيد من المساعدة.


## استخدام pygwalker في Jupyter Notebook

### البدء السريع

استورد pygwalker و pandas إلى دفتر Jupyter Notebook الخاص بك للبدء.

```python    
import pandas as pd
import pygwalker as pyg
```

يمكنك استخدام pygwalker دون تعطيل سير عملك الحالي. على سبيل المثال، يمكنك استدعاء PyGWalker مع إطار البيانات المحمّل بهذه الطريقة:

```python
df = pd.read_csv('./bike_sharing_dc.csv')
walker = pyg.walk(df)
```

![](https://docs-us.oss-us-west-1.aliyuncs.com/img/pygwalker/travel-ani-0-light.gif)

هذا كل شيء. الآن لديك واجهة تفاعلية لتحليل البيانات وتمثيلها بيانيًا عبر عمليات السحب والإفلات البسيطة.

![](https://docs-us.oss-us-west-1.aliyuncs.com/img/pygwalker/travel-ani-1-light.gif)

أشياء رائعة يمكنك القيام بها مع PyGwalker:

+ يمكنك تغيير نوع العلامة إلى أنواع أخرى لإنشاء رسوم بيانية (charts) مختلفة، مثل الرسم البياني الخطي:
![رسم بياني خطي في graphic walker](https://user-images.githubusercontent.com/8137814/221894699-b9623304-4eb1-4051-b29d-ca4a913fb7c7.png)

+ لمقارنة مقاييس (measures) مختلفة، يمكنك إنشاء عرض مجمّع (concat view) بإضافة أكثر من مقياس واحد إلى الصفوف/الأعمدة.
![رسم بياني مساحي في graphic walker](https://user-images.githubusercontent.com/8137814/224550839-7b8a2193-d3e9-4c11-a19e-ad8e5ec19539.png)

+ لإنشاء عرض مقسّم (facet view) من عدة عروض فرعية مقسمة حسب قيمة البُعد، ضع الأبعاد (dimensions) في الصفوف أو الأعمدة.
![رسم بياني للتشتت في graphic walker](https://user-images.githubusercontent.com/8137814/221894480-b5ec5df2-d0bb-45bc-aa3d-6479920b6fe2.png)

+ يحتوي PyGWalker على جدول بيانات قوي، يوفر عرضًا سريعًا للبيانات وتوزيعها، وملخصها الإحصائي. يمكنك أيضًا إضافة عوامل تصفية أو تغيير أنواع البيانات في الجدول.
<img width="1537" alt="معاينة بيانات pygwalker" src="https://github.com/Kanaries/pygwalker/assets/22167673/e3239932-bc3c-4de3-8387-1eabf2ca3a3a">

+ يمكنك حفظ نتيجة استكشاف البيانات في ملف محلي

### ممارسات أفضل

هناك بعض المعاملات المهمة التي يجب أن تعرفها عند استخدام pygwalker:

+ المعامل `spec_path`: مسار الملف المحلي لحفظ/تحميل تهيئة الرسم البياني (chart config).
+ المعامل `spec`: كائن تهيئة الرسم البياني، أو سلسلة JSON، أو معرّف التهيئة، أو عنوان URL بعيد.
+ المعامل `computation`: يحدد مكان تشغيل استعلامات البيانات. استخدم `"browser"` للحساب في الواجهة الأمامية (frontend) فقط، و `"kernel"` للحساب المحلي في Python المدعوم بـ DuckDB، و `"cloud"` للحساب السحابي من Kanaries، أو لا تمرّره إطلاقًا للحصول على السلوك التلقائي الافتراضي.
+ المعامل `kernel_computation`: قيمة منطقية (boolean) قديمة لاستخدام DuckDB محركًا للحساب. يُفضَّل استخدام `computation="kernel"` أو `computation="browser"`، ومن المقرر إزالة هذا الخيار القديم في PyGWalker 0.7.0.
+ المعامل `cloud_computation`: قيمة منطقية قديمة للحساب السحابي من Kanaries. يُفضَّل استخدام `computation="cloud"`، ومن المقرر إزالة هذا الخيار القديم في PyGWalker 0.7.0.
+ المعامل `use_kernel_calc`: اسم مستعار (alias) مهمل للحساب في النواة (kernel). يُفضَّل استخدام `computation="kernel"` أو `computation="browser"`، ومن المقرر إزالة هذا الخيار القديم في PyGWalker 0.7.0.

```python
df = pd.read_csv('./bike_sharing_dc.csv')
walker = pyg.walk(
    df,
    spec_path="./chart_meta_0.json",  # local file used to load and save chart state.
    computation="kernel",          # use DuckDB in the Python kernel for larger datasets.
)
```

للكود الجديد على سلسلة الإصدارات 0.6، يُفضَّل استخدام كائن `Walker` قابل لإعادة الاستخدام، ثم اختيار مكان عرضه:

```python
walker = pyg.Walker(df, spec_path="./chart_meta_0.json", computation="browser")
walker.show()       # auto-detects notebook or script mode
html = walker.to_html()
html = pyg.to_html(walker)
```

راجع [ملاحظات إصدار PyGWalker 0.6](./RELEASE_0_6.md) لمعرفة سياسة التوافق، والجدول الزمني لإيقاف الدعم (deprecation)، وبيئات التشغيل المختبرة.

بعد الاستكشاف في الواجهة، صدّر الحالة الحالية للرسم البياني ككود Python قابل لإعادة الإنتاج:

```python
code = walker.to_code(dataset_name="df")
print(code)
```

إذا كانت لديك مواصفات (spec) محفوظة قديمة، فرحّلها إلى البنية (schema) الحالية قبل إيداعها (commit):

```python
migrated_spec = pyg.spec.migrate(open("./old_chart_meta.json").read())
```

### مثال في دفتر محلي

* كود الدفتر: [اضغط هنا](https://github.com/Kanaries/pygwalker-offline-example)
* معاينة HTML للدفتر: [اضغط هنا](https://pygwalker-public-bucket.s3.amazonaws.com/demo.html)

### مثال في دفتر سحابي

* [استخدام PyGWalker في Kaggle](https://www.kaggle.com/code/lxy21495892/airbnb-eda-pygwalker-demo)
* [استخدام PyGWalker في Google Colab](https://colab.research.google.com/drive/171QUQeq-uTLgSj1u-P9DQig7Md1kpXQ2?usp=sharing)

### تصدير الرسوم البيانية برمجيًا

بعد حفظ رسم بياني من الواجهة، يمكنك استرجاع الصورة مباشرة من Python.

```python
walker = pyg.walk(df, spec_path="./chart_meta_0.json")
# edit the chart in the UI and click the save button
walker.save_chart_to_file("Chart 1", "chart1.svg", save_type="svg")
png_bytes = walker.export_chart_png("Chart 1")
svg_bytes = walker.export_chart_svg("Chart 1")
```

## استخدام pygwalker في Streamlit
يتيح لك Streamlit استضافة نسخة ويب من pygwalker دون الحاجة إلى فهم التفاصيل المتعلقة بكيفية عمل تطبيقات الويب.

فيما يلي بعض أمثلة التطبيقات المبنية باستخدام pygwalker و streamlit:
+ تطبيق [PyGWalker + streamlit لمجموعة بيانات مشاركة الدراجات](https://pygwalkerdemo-cxz7f7pt5oc.streamlit.app/)
+ [لوحة التحكم الخاصة بالزلازل](https://earthquake-dashboard-pygwalker.streamlit.app/)

[![](https://user-images.githubusercontent.com/22167673/271170853-5643c3b1-6216-4ade-87f4-41c6e6893eab.png)](https://earthquake-dashboard-pygwalker.streamlit.app/)

```python
from pygwalker.api.streamlit import StreamlitRenderer
import pandas as pd
import streamlit as st

# Adjust the width of the Streamlit page
st.set_page_config(
    page_title="Use Pygwalker In Streamlit",
    layout="wide"
)

# Add Title
st.title("Use Pygwalker In Streamlit")

# You should cache your pygwalker renderer, if you don't want your memory to explode
@st.cache_resource
def get_pyg_renderer() -> "StreamlitRenderer":
    df = pd.read_csv("./bike_sharing_dc.csv")
    # If you want to use feature of saving chart config, set `spec_io_mode="rw"`
    return StreamlitRenderer(df, spec_path="./gw_config.json", spec_io_mode="rw")


renderer = get_pyg_renderer()

renderer.explorer()
```

إذا كنت قد أنشأت بالفعل `Walker` قابل لإعادة الاستخدام، فيمكن لـ Streamlit عرضه مباشرة:

```python
import pygwalker as pyg
from pygwalker.api.streamlit import StreamlitRenderer

walker = pyg.Walker(df, spec_path="./gw_config.json", computation="kernel")
renderer = StreamlitRenderer(walker)
renderer.explorer()
```

## [مرجع واجهة برمجة التطبيقات (API Reference)](https://pygwalker-docs.vercel.app/api-reference/jupyter)

جدول معاملات `pygwalker.walk` الكامل موجود في [ملف README الإنجليزي](../README.md#api-reference) وفي [توثيق PyGWalker](https://pygwalker-docs.vercel.app/api-reference/jupyter#walk)، وهما المرجع المعتمد لأسماء المعاملات وقيمها الافتراضية.

## التطوير

التطوير المحلي موثّق في هذا المستودع (repository):

- الملف [AGENTS.md](../AGENTS.md) — خريطة المستودع، مجموعة أدوات التطوير بأمر واحد (`python scripts/dev.py`)، ومواقع السجلات (مكتوبة لكل من المساهمين من البشر والوكلاء الذكيين).
- الملف [docs/DEVELOPMENT.md](./DEVELOPMENT.md) — سير عمل التطوير مع إعادة التحميل الفوري (hot-reload) واستكشاف الأخطاء وإصلاحها.
- الملف [docs/ARCHITECTURE.md](./ARCHITECTURE.md) — كيفية بناء جزئي Python والواجهة الأمامية والتواصل بينهما.
- الملف [docs/CONTRIBUTING.md](./CONTRIBUTING.md) — أوامر التحقق، التكامل المستمر (CI)، وبناء الحزم.

انظر أيضًا الدليل المستضاف: [local-development](https://docs.kanaries.net/pygwalker/installation#local-development).

## البيئات المختبرة

- [x] Jupyter Notebook
- [x] Google Colab
- [x] Kaggle Code
- [x] Jupyter Lab
- [x] Jupyter Lite
- [x] Databricks Notebook (من الإصدار `0.1.4a0`)
- [x] Jupyter Extension for Visual Studio Code (من الإصدار `0.1.4a0`)
- [x] معظم تطبيقات الويب المتوافقة مع نواة IPython. (من الإصدار `0.1.4a0`)
- [x] **Streamlit (من الإصدار `0.1.4.9`)**، مفعّل عبر `pygwalker.api.streamlit.StreamlitRenderer`
- [x] DataCamp Workspace (من الإصدار `0.1.4a0`)
- [x] Panel. انظر [panel-graphic-walker](https://github.com/panel-extensions/panel-graphic-walker).
- [x] marimo (من الإصدار `0.4.9.11`)
- [ ] Hex Projects 
- [ ] ...لا تتردد في رفع مشكلة (issue) لبيئات إضافية.

## التهيئة وسياسة الخصوصية (pygwalker >= 0.3.10)

يمكنك استخدام `pygwalker config` لضبط إعدادات الخصوصية لديك.

```bash
$ pygwalker config --help

usage: pygwalker config [-h] [--set [key=value ...]] [--reset [key ...]] [--reset-all] [--list]

Modify configuration file. (default: ~/Library/Application Support/pygwalker/config.json) 
Available configurations:

- privacy  ['offline', 'update-only', 'events'] (default: update-only).
    "offline": fully offline, no data is send or api is requested
    "update-only": only check whether this is a new version of pygwalker to update
    "events": legacy alias for "update-only".
    
- kanaries_token  ['your kanaries token'] (default: empty string).
    your kanaries token, you can get it from https://kanaries.net.
    refer: https://space.kanaries.net/t/how-to-get-api-key-of-kanaries.
    by kanaries token, you can use kanaries service in pygwalker, such as share chart, share config.
    

options:
  -h, --help            show this help message and exit
  --set [key=value ...]
                        Set configuration. e.g. "pygwalker config --set privacy=update-only"
  --reset [key ...]     Reset user configuration and use default values instead. e.g. "pygwalker config --reset privacy"
  --reset-all           Reset all user configuration and use default values instead. e.g. "pygwalker config --reset-all"
  --list                List current used configuration.
```

لمزيد من التفاصيل، انظر: [How to set your privacy configuration?](https://github.com/Kanaries/pygwalker/wiki/How-to-set-your-privacy-configuration%3F)

# الترخيص

[Apache License 2.0](https://github.com/Kanaries/pygwalker/blob/main/LICENSE)

# إرشادات المساهمة
نشجعك على المساهمة في PyGWalker بأي طريقة تناسب اهتماماتك. وقد يشمل ذلك:
- الإجابة عن الأسئلة وتقديم الدعم
- مشاركة الأفكار للميزات الجديدة
- الإبلاغ عن الأخطاء والمشكلات
- المساهمة بالكود في المشروع
- تقديم اقتراحات لتحسين الموقع والتوثيق

# الموارد

> تم إصدار PyGWalker Cloud! يمكنك الآن حفظ رسومك البيانية في السحابة، ونشر الخلية التفاعلية كتطبيق ويب، واستخدام ميزات متقدمة مدعومة بـ GPT. اطّلع على [PyGWalker Cloud](https://kanaries.net/pygwalker?from=gh_md) لمزيد من التفاصيل.

+ اطّلع على مزيد من الموارد حول PyGWalker على [Kanaries PyGWalker](https://kanaries.net/pygwalker)
+ الورقة البحثية لـ PyGWalker [PyGWalker: On-the-fly Assistant for Exploratory Visual Data Analysis
](https://arxiv.org/abs/2406.11637)
+ نعمل أيضًا على [RATH](https://kanaries.net): برنامج مفتوح المصدر لأتمتة تحليل البيانات الاستكشافي، يعيد تعريف سير عمل تجهيز البيانات (data wrangling) واستكشافها وتمثيلها بيانيًا عبر أتمتة مدعومة بالذكاء الاصطناعي. اطّلع على [موقع Kanaries](https://kanaries.net) و [RATH GitHub](https://github.com/Kanaries/Rath) لمزيد من التفاصيل!
+ فيديو [YouTube: كيف تستكشف البيانات باستخدام PyGWalker في Python
](https://youtu.be/rprn79wfB9E?si=lAsJn1cAQnb-EklD)
+ [استخدم pygwalker لبناء تطبيق تحليل مرئي في Streamlit](https://docs.kanaries.net/pygwalker/use-pygwalker-with-streamlit)
+ استخدم [panel-graphic-walker](https://github.com/panel-extensions/panel-graphic-walker) لبناء تطبيقات التمثيل البياني للبيانات باستخدام Panel.
+ إذا واجهت أي مشكلات واحتجت إلى دعم، يرجى الانضمام إلى قناتنا على [Discord](https://discord.gg/Z4ngFWXz2U) أو رفع مشكلة على GitHub.
+ إذا أعجبك pygwalker فشاركه على منصات التواصل الاجتماعي هذه!
[![Reddit](https://img.shields.io/badge/share%20on-reddit-red?style=flat-square&logo=reddit)](https://reddit.com/submit?url=https://github.com/Kanaries/pygwalker&title=Say%20Hello%20to%20pygwalker%3A%20Combining%20Jupyter%20Notebook%20with%20a%20Tableau-like%20UI)
[![HackerNews](https://img.shields.io/badge/share%20on-hacker%20news-orange?style=flat-square&logo=ycombinator)](https://news.ycombinator.com/submitlink?u=https://github.com/Kanaries/pygwalker)
[![Twitter](https://img.shields.io/badge/share%20on-twitter-03A9F4?style=flat-square&logo=twitter)](https://twitter.com/share?url=https://github.com/Kanaries/pygwalker&text=Say%20Hello%20to%20pygwalker%3A%20Combining%20Jupyter%20Notebook%20with%20a%20Tableau-alternative%20UI)
[![Facebook](https://img.shields.io/badge/share%20on-facebook-1976D2?style=flat-square&logo=facebook)](https://www.facebook.com/sharer/sharer.php?u=https://github.com/Kanaries/pygwalker)
[![LinkedIn](https://img.shields.io/badge/share%20on-linkedin-3949AB?style=flat-square&logo=linkedin)](https://www.linkedin.com/shareArticle?url=https://github.com/Kanaries/pygwalker&&title=Say%20Hello%20to%20pygwalker%3A%20Combining%20Jupyter%20Notebook%20with%20a%20Tableau-alternative%20UI)
