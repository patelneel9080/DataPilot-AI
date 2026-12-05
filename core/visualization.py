import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


MAX_POINTS = 30_000
MONOCHROME = ["#171717", "#525252", "#737373", "#a3a3a3", "#d4d4d4"]


def sample_dataframe(df, max_points=MAX_POINTS):
    if len(df) <= max_points:
        return df, False
    return df.sample(n=max_points, random_state=42), True


def make_chart(df, chart_type, x=None, y=None, category=None, aggregation="count"):
    data, sampled = sample_dataframe(df)
    columns = set(df.columns)
    x = x if x in columns else None
    y = y if y in columns else None
    category = category if category in columns else None
    if chart_type == "Histogram" and x:
        fig = px.histogram(data, x=x, color=category if category and category != "None" else None,
                           color_discrete_sequence=MONOCHROME)
    elif chart_type == "Bar" and x:
        if y and y != "None":
            if aggregation == "mean":
                group_col = category or x
                grouped = data.groupby(group_col, observed=True, dropna=False)[y].mean().reset_index()
            elif aggregation == "sum":
                group_col = category or x
                grouped = data.groupby(group_col, observed=True, dropna=False)[y].sum().reset_index()
            elif aggregation == "median":
                group_col = category or x
                grouped = data.groupby(group_col, observed=True, dropna=False)[y].median().reset_index()
            else:
                group_col = category or x
                grouped = data.groupby(group_col, observed=True, dropna=False)[y].count().reset_index()
        else:
            grouped = data[x].value_counts(dropna=False).head(50).rename_axis(x).reset_index(name="count")
        bar_x = x if x in grouped.columns else grouped.columns[0]
        bar_y = y if y and y in grouped.columns else grouped.columns[-1]
        fig = px.bar(grouped, x=bar_x, y=bar_y, color_discrete_sequence=MONOCHROME)
    elif chart_type == "Line" and x:
        fig = px.line(data, x=x, y=y if y and y != "None" else None,
                      color=category if category and category != "None" else None,
                      color_discrete_sequence=MONOCHROME)
    elif chart_type == "Scatter" and x and y:
        fig = px.scatter(data, x=x, y=y, color=category if category and category != "None" else None,
                         color_discrete_sequence=MONOCHROME)
    elif chart_type == "Box" and y:
        fig = px.box(data, x=x if x and x != "None" else None, y=y,
                     color=category if category and category != "None" else None,
                     color_discrete_sequence=MONOCHROME)
    elif chart_type == "Violin" and y:
        fig = px.violin(data, x=x if x and x != "None" else None, y=y,
                        color=category if category and category != "None" else None, box=True,
                        color_discrete_sequence=MONOCHROME)
    elif chart_type == "Correlation heatmap":
        corr = data.select_dtypes(include=[np.number]).corr()
        if corr.empty or len(corr.columns) < 2:
            fig = go.Figure()
            fig.add_annotation(text="Select a dataset with at least two numerical columns",
                               showarrow=False, xref="paper", yref="paper", x=0.5, y=0.5)
        else:
            fig = px.imshow(corr, text_auto=".2f", aspect="auto", color_continuous_scale="Greys", zmin=-1, zmax=1)
    elif chart_type == "Pie" and x:
        counts = data[x].value_counts(dropna=False).head(20)
        fig = px.pie(names=counts.index.astype(str), values=counts.values,
                     color_discrete_sequence=MONOCHROME)
    else:
        fallback_col = x or y
        fig = go.Figure()
        if fallback_col:
            if pd.api.types.is_numeric_dtype(data[fallback_col]):
                fig = px.histogram(data, x=fallback_col)
            else:
                counts = data[fallback_col].value_counts(dropna=False).head(50)
                fig = px.bar(x=counts.index.astype(str), y=counts.values,
                             color_discrete_sequence=MONOCHROME)
        else:
            fig.add_annotation(text="Select an X or Y axis",
                               showarrow=False, xref="paper", yref="paper", x=0.5, y=0.5)
    fig.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=40, b=20),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#171717"), colorway=MONOCHROME)
    return fig, sampled
