
import plotly.graph_objects as go



import plotly.graph_objects as go


def create_signal_plot(x_values, signal_values, title="نمایش سیگنال"):
    """Create an interactive Plotly signal plot."""

    if len(x_values) != len(signal_values):
        raise ValueError(
            "The number of position values must match "
            "the number of signal values."
        )

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=x_values,
            y=signal_values,
            mode="lines",
            name="سیگنال",
            line=dict(width=1.5),
            hovertemplate=(
                "موقعیت: %{x}<br>"
                "مقدار سیگنال: %{y:.4f}"
                "<extra></extra>"
            ),
        )
    )

    fig.update_layout(
        title=title,
        xaxis_title="موقعیت / شماره نمونه",
        yaxis_title="دامنه سیگنال",
        template="plotly_white",
        hovermode="x unified",
        height=480,
        margin=dict(l=50, r=30, t=60, b=50),
        font=dict(family="Vazirmatn, sans-serif"),
    )

    fig.update_xaxes(showgrid=True, zeroline=False)
    fig.update_yaxes(showgrid=True, zeroline=True)

    return fig

