from typing import Any

import altair as alt


def build_bar_chart(
    chart_data: dict[str, list[Any]],
    x_axis: str,
    y_axis: str,
    title: str
) -> alt.Chart:
    rows = [
        {x_axis: label, y_axis: value}
        for label, value in zip(
            chart_data[x_axis],
            chart_data[y_axis],
            strict=True
        )
    ]

    return (
        alt.Chart(alt.Data(values=rows))
        .mark_bar()
        .encode(
            x=alt.X(
                f"{y_axis}:Q",
                title=y_axis.replace("_", " ").title(),
                scale=alt.Scale(domainMin=0),
                axis=alt.Axis(format=",.2f")
            ),
            y=alt.Y(
                f"{x_axis}:N",
                title=None,
                sort=alt.SortField(field=y_axis, order="descending")
            ),
            tooltip=[
                alt.Tooltip(
                    f"{x_axis}:N",
                    title=x_axis.replace("_", " ").title()
                ),
                alt.Tooltip(
                    f"{y_axis}:Q",
                    title=y_axis.replace("_", " ").title(),
                    format=",.2f"
                )
            ]
        )
        .properties(title=title)
    )
