import dash
import dash_bootstrap_components as dbc
from dash import html, dcc
import callbacks   # импорт регистрирует все callback'и

app = dash.Dash(__name__,
                title="ChemBot",
                external_stylesheets=[dbc.themes.BOOTSTRAP, dbc.icons.FONT_AWESOME],
                suppress_callback_exceptions=True)

app.layout = dbc.Container([
    dbc.Row([
        dbc.Col(html.H2("ChemBot", className="text-primary"), width="auto"),
        dbc.Col(
            dbc.Tabs([
                dbc.Tab(label="Конфигурация хранилища", tab_id="tab-storage", activeTabClassName="fw-bold"),
                dbc.Tab(label="Конфигурация реакций", tab_id="tab-reactions", activeTabClassName="fw-bold"),
                dbc.Tab(label="Предсказание условий", tab_id="tab-predict", activeTabClassName="fw-bold", disabled=True),
            ], id="main-tabs", active_tab="tab-storage"),
            width="auto"
        )
    ], className="my-2"),

    html.Div(id="tab-content"),

    # Глобальные Store
    dcc.Store(id="selected-tube", data=None),
], fluid=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True, port=8052)
    # app.run(debug=True, port=8052)