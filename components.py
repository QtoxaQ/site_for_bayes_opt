import dash_bootstrap_components as dbc
from dash import html, dcc
import data
import json

COLORS = {
    'empty': '#f8f9fa',
    'available': '#98FB98',
    'substance': '#4ECDC4',
}

BORDER_COLORS = {
    'empty': '#dee2e6',
    'available': '#198754',
    'substance': '#0d6efd',
}

def create_storage_grid():
    # ... (весь код функции оставляем без изменений)
    cells = []
    for row in range(12):
        for col in range(8):
            slot_id = row * 8 + col + 1
            info = data.storage_dict.get(slot_id, {'type': 'empty'})
            color = COLORS.get(info.get('type', 'empty'), COLORS['empty'])
            border_color = BORDER_COLORS.get(info.get('type', 'empty'), COLORS['empty'])
            border_width = '3px' if info.get('type') != 'empty' else '1px'
            cell = html.Div(
                str(slot_id) if info.get('type') == 'empty' else "",
                id={'type': 'storage-cell', 'slot': slot_id},
                style={
                    'width': '48px', 'height': '48px', 'borderRadius': '50%',
                    'backgroundColor': color,
                    'border': f'{border_width} solid {border_color}',
                    'display': 'flex', 'alignItems': 'center', 'justifyContent': 'center',
                    'fontSize': '13px', 'fontWeight': 'bold',
                    'color': '#fff' if info.get('type') != 'empty' else '#555',
                    'cursor': 'pointer', 'transition': 'all 0.2s',
                    'boxShadow': '0 2px 4px rgba(0,0,0,0.1)' if info.get('type') != 'empty' else 'none'
                }
            )
            cells.append(cell)
    return html.Div(
        cells,
        style={
            'display': 'grid', 'gridTemplateColumns': 'repeat(8, 50px)', 'gap': '12px',
            'justifyContent': 'center', 'padding': '20px 20px',
            'backgroundColor': '#f8f9fa', 'border': '2px solid #0d6efd',
            'borderRadius': '12px', 'margin': '0 auto', 'width': 'fit-content'
        }
    )

def create_reactor_grid(zone_id):
    # ... (весь код функции оставляем без изменений)
    cells = []
    for slot_id in range(1, 17):
        is_available = data.reactor_dict[zone_id].get(slot_id) == 'available'
        color = COLORS['available'] if is_available else COLORS['empty']
        border_color = '#198754' if is_available else '#dee2e6'
        border_width = '3px' if is_available else '1px'
        cell = html.Div(
            str(slot_id),
            id={'type': 'reactor-cell', 'zone': zone_id, 'slot': slot_id},
            style={
                'width': '48px', 'height': '48px', 'borderRadius': '50%',
                'backgroundColor': color,
                'border': f'{border_width} solid {border_color}',
                'display': 'flex', 'alignItems': 'center', 'justifyContent': 'center',
                'fontSize': '13px', 'fontWeight': 'bold',
                'color': '#fff' if is_available else '#555',
                'cursor': 'pointer', 'transition': 'all 0.2s',
                'boxShadow': '0 2px 4px rgba(0,0,0,0.1)' if is_available else 'none'
            }
        )
        cells.append(cell)
    return html.Div(
        cells,
        style={
            'display': 'grid', 'gridTemplateColumns': 'repeat(4, 50px)', 'gap': '12px',
            'justifyContent': 'center', 'padding': '20px 20px',
            'backgroundColor': '#f8f9fa', 'border': '2px solid #0d6efd',
            'borderRadius': '12px', 'margin': '0 auto', 'width': 'fit-content'
        }
    )

# --- НОВЫЕ КОМПОНЕНТЫ ВЕРСТКИ (ВКЛАДКИ) ---

def create_storage_tab_layout():
    """Лейаут первой вкладки (Хранилище)"""
    return dbc.Row([
        dbc.Col([
            html.H4("Хранилище реагентов", className="text-center"),
            html.Div(id="storage-grid-container", children=create_storage_grid())
        ], width=5),

        dbc.Col([
            html.H4("Информация о пробирке", className="text-center"),
            dbc.Card(
                dbc.CardBody([
                    html.H5(id="tube-slot-number", children="Слот не выбран", className="mb-2"),
                    html.P(id="tube-status-text", children="", style={"fontStyle": "italic", "color": "#6c757d"}),

                    html.Div(id="substance-fields", children=[
                        dbc.Label("SMILES"),
                        dbc.Input(id="edit-smiles", type="text", className="mb-2"),
                        dbc.Label("Объём (Л)"),
                        dbc.Input(id="edit-volume", type="number", step="any", className="mb-2"),
                        dbc.Label("Концентрация (M)"),
                        dbc.Input(id="edit-conc", type="number", step="any", className="mb-2"),
                        dbc.Label("Плотность"),
                        dbc.Input(id="edit-density", type="number", step="any", className="mb-2"),
                        dbc.Label("SMILES растворителя (для растворов)"),
                        dbc.Input(id="edit-solvent", type="text", className="mb-2"),
                    ], style={"display": "none"}),

                    html.Div(id="button-container", children=[
                        html.Div(dbc.Button("Добавить как available", color="success", id="btn-add", className="w-100"),
                                 id="div-btn-add", style={"display": "none", "flex": "1"}),
                        html.Div(dbc.Button("Заполнить веществом", color="primary", id="btn-fill", className="w-100"),
                                 id="div-btn-fill", style={"display": "none", "flex": "1"}),
                        html.Div(dbc.Button("Сохранить изменения", color="primary", id="btn-save", className="w-100"),
                                 id="div-btn-save", style={"display": "none", "flex": "1"}),
                        html.Div(dbc.Button("Удалить", color="danger", outline=True, id="btn-delete", className="w-100"),
                                 id="div-btn-delete", style={"display": "none", "flex": "1"}),
                    ], style={"display": "flex", "gap": "10px", "marginTop": "10px"})
                ]),
                style={"minHeight": "500px", "border": "2px solid #0d6efd", "borderRadius": "12px"}
            )
        ], width=4),

        dbc.Col([
            html.H4("Реактор 3", className="text-center"),
            create_reactor_grid(3),
            html.H4("Реактор 2", className="text-center mt-2"),
            create_reactor_grid(2),
            html.H4("Реактор 1", className="text-center mt-2"),
            create_reactor_grid(1),
        ], width=3),
    ], className="g-4 mt-2")

def create_reactions_tab_layout():
    """Лейаут второй вкладки (Реакции)"""
    # Инициализируем текст из текущего состояния
    initial_content = json.dumps(data.reactions_list, indent=2, ensure_ascii=False) if data.reactions_list else "[]"

    return dbc.Row([
        dbc.Col([
            html.H3("Информация о реакции", className="text-center"),
            dbc.Card(
                dbc.CardBody([
                    html.Div(id='substance-fields-reactions', children=[
                        dbc.Label("Введите SMILES реакции (продукт должен быть один):"),
                        dbc.Input(id='reaction-input', placeholder="Пример: CCO.CC(=O)O>CC(=O)O>CC(=O)OCC", type='text', className="mb-2"),
                        dbc.Label("Соотношение реактантов:"),
                        dbc.Input(id='reactants-input', placeholder="Пример: 1:1.5:2", type='text', className="mb-2"),
                        dbc.Label("Соотношение катализаторов (при наличии):"),
                        dbc.Input(id='catalyst-input', placeholder="Пример: 1 или 0.05:2", type='text', className="mb-2"),
                        dbc.Label("Плотность реактантов:"),
                        dbc.Input(id='density1-input', placeholder="Пример: 1.0:0.784", type='text', className="mb-2"),
                        dbc.Label("Плотность катализаторов:"),
                        dbc.Input(id='density2-input', placeholder="Пример: 1.0:0.784", type='text', className="mb-2"),
                        dbc.Label("Температура (°C):"),
                        dbc.Input(id="temp-input", value=25, min=25, max=100, type='number', step=1.0, className="mb-2"),
                        dbc.Label("Время анализа (сек) (можно указать несколько):"),
                        dbc.Input(id="time-input", placeholder="Пример: 3600, 5400", type='text', className="mb-2"),
                        dbc.Label("Количество продукта (Моль):"),
                        dbc.Input(id="quantity-input", value=0.0001, type='number', step=0.0001, className="mb-2", disabled=True),
                        dbc.Label("Методика анализа:"),
                        dbc.Select(id="methods-input", options=data.methods_options, value=None),
                    ], style={"padding": "3px", "height": "560px", "overflowY": "scroll"}),
                    html.Hr(),
                    
                    html.Div(id='button-container-reactions', children=[
                        dbc.Button("Записать реакцию", color="success", id='submit1-button', className="w-100"),
                        dbc.Button("Удалить последнюю", color="primary", id='submit2-button', className="w-100"),
                        dbc.Button("Удалить все", color="danger", outline=True, id='submit3-button', className="w-100"),
                    ], style={'display': 'flex', 'gap': '10px', 'marginTop': '10px', 'height': '50px'}),
                    
                    # Плашка для вывода ошибок валидации
                    html.Div(id="reaction-error-msg", className="text-danger mt-2 fw-bold", style={"display": "none", "textAlign": "center"})
                ]),
                style={'border': '2px solid #0d6efd', 'borderRadius': '12px', "height": "700px"}
            ),
        ], width=6),

        dbc.Col([
            html.H3("Список реакций", className="text-center"),
            html.Div(
                id="file-content",
                children=initial_content,
                style={"padding": "10px", 'border': '2px solid #0d6efd', "borderRadius": "12px", "height": "700px", "overflowY": "scroll", "whiteSpace": "pre-wrap", "backgroundColor": "#f9f9f9"}
            )
        ], width=6),
    ], className="g-4 mt-2")