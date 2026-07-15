import json
import re
import dash
from dash import Input, Output, State, callback
import dash_bootstrap_components as dbc
import data
from components import create_storage_grid, COLORS

# Callback 1 – клик по ячейке хранилища
@callback(
    [Output('tube-slot-number', 'children'),
     Output('tube-status-text', 'children'),
     Output('tube-status-text', 'style'),
     Output('div-btn-add', 'style'),
     Output('div-btn-fill', 'style'),
     Output('div-btn-save', 'style'),
     Output('div-btn-delete', 'style'),
     Output('substance-fields', 'style'),
     Output('edit-smiles', 'value'),
     Output('edit-volume', 'value'),
     Output('edit-conc', 'value'),
     Output('edit-density', 'value'),
     Output('edit-solvent', 'value'),
     Output('selected-tube', 'data'),
     Output('storage-grid-container', 'children', allow_duplicate=True)],
    Input({'type': 'storage-cell', 'slot': dash.ALL}, 'n_clicks'),
    State('selected-tube', 'data'),
    prevent_initial_call=True
)
def update_card_on_click(n_clicks, current_slot):
    ctx = dash.callback_context
    if not ctx.triggered or len(ctx.triggered) != 1:
        raise dash.exceptions.PreventUpdate

    trigger = ctx.triggered[0]['prop_id']
    if 'storage-cell' not in trigger:
        raise dash.exceptions.PreventUpdate

    try:
        match = re.search(r'"slot":\s*(\d+)', trigger)
        slot_id = int(match.group(1))
    except:
        raise dash.exceptions.PreventUpdate

    info = data.storage_dict.get(slot_id, {'type': 'empty'})

    style_hidden = {'display': 'none'}
    style_visible = {'display': 'block'}
    style_italic = {'fontStyle': 'italic', 'color': '#6c757d'}

    title = f"Слот {slot_id}"
    status_text = ""
    status_style = style_hidden
    div_add_style = style_hidden
    div_fill_style = style_hidden
    div_save_style = style_hidden
    div_delete_style = style_hidden
    fields_style = style_hidden
    smiles_val = ""
    vol_val = 0.0011
    conc_val = None
    dens_val = None
    solv_val = ""

    if info.get('type') == 'empty':
        status_text = "Пусто"
        status_style = style_italic
        div_add_style = style_visible
    elif info.get('type') == 'available':
        status_text = "Доступен"
        status_style = style_italic
        div_fill_style = style_visible
        div_delete_style = style_visible
    else:  # substance
        data_item = info['data']
        div_save_style = style_visible
        div_delete_style = style_visible
        fields_style = style_visible
        smiles_val = data_item.get('smiles', '')
        vol_val = data_item.get('volume', 0.0011)
        conc_val = data_item.get('concentration')
        dens_val = data_item.get('density')
        solv_val = ",".join(data_item.get('solvent_smiles', [])) if data_item.get('solvent_smiles') else ""

    return (title, status_text, status_style,
            div_add_style, div_fill_style, div_save_style, div_delete_style,
            fields_style, smiles_val, vol_val, conc_val, dens_val, solv_val,
            slot_id, dash.no_update)

# Callback 2 – кнопки действий
@callback(
    [Output('tube-slot-number', 'children', allow_duplicate=True),
     Output('tube-status-text', 'children', allow_duplicate=True),
     Output('tube-status-text', 'style', allow_duplicate=True),
     Output('div-btn-add', 'style', allow_duplicate=True),
     Output('div-btn-fill', 'style', allow_duplicate=True),
     Output('div-btn-save', 'style', allow_duplicate=True),
     Output('div-btn-delete', 'style', allow_duplicate=True),
     Output('substance-fields', 'style', allow_duplicate=True),
     Output('edit-smiles', 'value', allow_duplicate=True),
     Output('edit-volume', 'value', allow_duplicate=True),
     Output('edit-conc', 'value', allow_duplicate=True),
     Output('edit-density', 'value', allow_duplicate=True),
     Output('edit-solvent', 'value', allow_duplicate=True),
     Output('storage-grid-container', 'children', allow_duplicate=True)],
    [Input('btn-add', 'n_clicks'),
     Input('btn-fill', 'n_clicks'),
     Input('btn-delete', 'n_clicks'),
     Input('btn-save', 'n_clicks')],
    [State('selected-tube', 'data'),
     State('edit-smiles', 'value'),
     State('edit-volume', 'value'),
     State('edit-conc', 'value'),
     State('edit-density', 'value'),
     State('edit-solvent', 'value')],
    prevent_initial_call=True
)
def handle_buttons(btn_add, btn_fill, btn_delete, btn_save,
                   slot_id, smiles, volume, conc, density, solvent):
    ctx = dash.callback_context
    if not ctx.triggered or slot_id is None:
        raise dash.exceptions.PreventUpdate

    trigger = ctx.triggered[0]['prop_id']
    info = data.storage_dict.get(slot_id, {'type': 'empty'})

    if 'btn-add' in trigger:
        if info.get('type') == 'empty':
            data.storage_dict[slot_id] = {'type': 'available', 'data': None}
            data.save_tubes_storage(data.storage_dict)
    elif 'btn-fill' in trigger:
        if info.get('type') == 'available':
            new_data = {
                "smiles": "",
                "volume": 0.0011,
                "mols": None,
                "state": "liquid",
                "density": None,
                "concentration": None,
                "solvent_smiles": None
            }
            data.storage_dict[slot_id] = {'type': 'substance', 'data': new_data}
            data.save_tubes_storage(data.storage_dict)
    elif 'btn-delete' in trigger:
        if info.get('type') != 'empty':
            data.storage_dict[slot_id] = {'type': 'empty', 'data': None}
            data.save_tubes_storage(data.storage_dict)
    elif 'btn-save' in trigger:
        if info.get('type') == 'substance':
            solvent_list = None
            if solvent:
                solvent_list = [s.strip() for s in solvent.split(',') if s.strip()]
            info['data']['smiles'] = smiles if smiles else ""
            info['data']['volume'] = volume if volume is not None else 0.0011
            info['data']['concentration'] = conc if conc else None
            info['data']['density'] = density if density else None
            info['data']['solvent_smiles'] = solvent_list
            data.save_tubes_storage(data.storage_dict)

    # Перерисовка карточки
    info = data.storage_dict.get(slot_id, {'type': 'empty'})
    style_hidden = {'display': 'none'}
    style_visible = {'display': 'block'}
    style_italic = {'fontStyle': 'italic', 'color': '#6c757d'}

    title = f"Слот {slot_id}"
    status_text = ""
    status_style = style_hidden
    div_add_style = style_hidden
    div_fill_style = style_hidden
    div_save_style = style_hidden
    div_delete_style = style_hidden
    fields_style = style_hidden
    smiles_val = ""
    vol_val = 0.0011
    conc_val = None
    dens_val = None
    solv_val = ""

    if info.get('type') == 'empty':
        status_text = "Пусто"
        status_style = style_italic
        div_add_style = style_visible
    elif info.get('type') == 'available':
        status_text = "Доступен"
        status_style = style_italic
        div_fill_style = style_visible
        div_delete_style = style_visible
    else:
        data_item = info['data']
        div_save_style = style_visible
        div_delete_style = style_visible
        fields_style = style_visible
        smiles_val = data_item.get('smiles', '')
        vol_val = data_item.get('volume', 0.0011)
        conc_val = data_item.get('concentration')
        dens_val = data_item.get('density')
        solv_val = ",".join(data_item.get('solvent_smiles', [])) if data_item.get('solvent_smiles') else ""

    return (title, status_text, status_style,
            div_add_style, div_fill_style, div_save_style, div_delete_style,
            fields_style, smiles_val, vol_val, conc_val, dens_val, solv_val,
            create_storage_grid())

# Callback 3 – реакторы
@callback(
    Output({'type': 'reactor-cell', 'zone': dash.ALL, 'slot': dash.ALL}, 'style'),
    Input({'type': 'reactor-cell', 'zone': dash.ALL, 'slot': dash.ALL}, 'n_clicks'),
    State({'type': 'reactor-cell', 'zone': dash.ALL, 'slot': dash.ALL}, 'id'),
    prevent_initial_call=True
)
def toggle_reactor_well(n_clicks, ids):
    ctx = dash.callback_context
    if not ctx.triggered:
        raise dash.exceptions.PreventUpdate

    trigger = ctx.triggered[0]['prop_id']
    try:
        zone_match = re.search(r'"zone":\s*(\d+)', trigger)
        slot_match = re.search(r'"slot":\s*(\d+)', trigger)
        zone_id = int(zone_match.group(1))
        slot_id = int(slot_match.group(1))
    except:
        raise dash.exceptions.PreventUpdate

    current = data.reactor_dict[zone_id].get(slot_id)
    if current == 'available':
        data.reactor_dict[zone_id].pop(slot_id, None)
    else:
        data.reactor_dict[zone_id][slot_id] = 'available'

    data.save_reactor_to_file()

    new_styles = []
    for rid in [3, 2, 1]:
        for sid in range(1, 17):
            is_avail = data.reactor_dict[rid].get(sid) == 'available'
            color = COLORS['available'] if is_avail else COLORS['empty']
            border_color = '#198754' if is_avail else '#dee2e6'
            border_width = '3px' if is_avail else '1px'
            style = {
                'width': '48px', 'height': '48px', 'borderRadius': '50%',
                'backgroundColor': color,
                'border': f'{border_width} solid {border_color}',
                'display': 'flex', 'alignItems': 'center', 'justifyContent': 'center',
                'fontSize': '13px', 'fontWeight': 'bold',
                'color': '#fff' if is_avail else '#555',
                'cursor': 'pointer', 'transition': 'all 0.2s',
                'boxShadow': '0 2px 4px rgba(0,0,0,0.1)' if is_avail else 'none'
            }
            new_styles.append(style)
    return new_styles

# Callback 4 – Маршрутизатор вкладок (рендерит интерфейс при переключении)
@callback(
    Output("tab-content", "children"),
    Input("main-tabs", "active_tab")
)
def render_tab_content(active_tab):
    if active_tab == "tab-storage":
        from components import create_storage_tab_layout
        return create_storage_tab_layout()
    elif active_tab == "tab-reactions":
        from components import create_reactions_tab_layout
        return create_reactions_tab_layout()
    return html.Div("Вкладка в разработке", className="p-4 text-center")


# Callback 5 – Логика конфигуратора реакций (добавление, удаление, валидация)
@callback(
    [Output("file-content", "children"),
     Output("reaction-error-msg", "children"),
     Output("reaction-error-msg", "style")],
    [Input("submit1-button", "n_clicks"),
     Input("submit2-button", "n_clicks"),
     Input("submit3-button", "n_clicks")],
    [State("reaction-input", "value"),
     State("reactants-input", "value"),
     State("catalyst-input", "value"),
     State("density1-input", "value"),
     State("density2-input", "value"),
     State("temp-input", "value"),
     State("time-input", "value"),
     State("quantity-input", "value"),
     State("methods-input", "value")],
    prevent_initial_call=True
)
def handle_reactions(n1_clicks, n2_clicks, n3_clicks,
                     reaction, reactants, catalyst,
                     density1, density2, temp,
                     time, quantity, methods):
    ctx = dash.callback_context
    if not ctx.triggered:
        raise dash.exceptions.PreventUpdate

    btn_id = ctx.triggered[0]['prop_id'].split('.')[0]

    error_msg = ""
    error_style = {"display": "none"}

    if btn_id == 'submit1-button':
        # ВАЛИДАЦИЯ: Блокируем запись, если обязательные поля пустые
        if not all([reaction, reactants, time, methods]):
            error_msg = "Заполните все обязательные поля (SMILES, Реактанты, Время и Методика)!"
            error_style = {"display": "block"}
            current_content = json.dumps(data.reactions_list, indent=2, ensure_ascii=False) if data.reactions_list else "[]"
            return current_content, error_msg, error_style

        # Безопасный парсинг строк
        reactants_list = str(reactants).split(':') if reactants else []
        density1_list = str(density1).split(':') if density1 else []
        density2_list = str(density2).split(':') if density2 else []

        reactants_dict = {}
        reactants_states = {}
        reactants_density = {}
        
        for i, stoichiometry in enumerate(reactants_list):
            key = str(i + 1)
            # Если ввели float (напр. 1.5) - конвертируем, иначе оставляем строкой
            val = float(stoichiometry) if stoichiometry.replace('.', '', 1).isdigit() else stoichiometry
            reactants_dict[key] = val
            reactants_states[key] = "liquid"
            reactants_density[key] = float(density1_list[i]) if i < len(density1_list) else 1.0

        catalyst_dict = {}
        catalyst_states = {}
        catalyst_density = {}
        
        if catalyst:
            catalyst_list = str(catalyst).split(':')
            for i, stoichiometry in enumerate(catalyst_list):
                key = str(i + 1)
                val = float(stoichiometry) if stoichiometry.replace('.', '', 1).isdigit() else stoichiometry
                catalyst_dict[key] = val
                catalyst_states[key] = "liquid"
                catalyst_density[key] = float(density2_list[i]) if i < len(density2_list) else 1.0

        # Парсим время с защитой от пробелов (например: "3600, 5400")
        parsed_time = [int(t.strip()) for t in str(time).split(',') if t.strip().isdigit()]

        record = {
            "num": len(data.reactions_list) + 1,
            "reaction": reaction,
            "stoichiometry": {
                "reactants": reactants_dict,
                "products": {"1": 1.0}
            },
            "target": {
                "product": True,
                "idx": 1,
                "mols": float(quantity) if quantity else 0.0001,
                "mass": None
            },
            "states": {
                "reactants": reactants_states,
                "products": {"1": None}
            },
            "density": {
                "reactants": reactants_density
            },
            "solvent": {"density": 1.0, "smiles": "O"},
            "sample_dilution_ratio": 10,
            "chromatograph_method": methods,
            "reaction_type": "synthesis",
            "procedure_type": "synthesis",
            "temperature": float(temp) if temp else 25.0,
            "time": parsed_time
        }

        if catalyst:
            record["stoichiometry"]["reagents"] = catalyst_dict
            record["states"]["reagents"] = catalyst_states
            record["density"]["reagents"] = catalyst_density

        data.reactions_list.append(record)
        data.save_reactions(data.reactions_list)

    elif btn_id == 'submit2-button':
        if data.reactions_list:
            data.reactions_list.pop()
            data.save_reactions(data.reactions_list)

    elif btn_id == 'submit3-button':
        data.reactions_list = []
        data.save_reactions(data.reactions_list)

    # Обновляем контент
    content = json.dumps(data.reactions_list, indent=2, ensure_ascii=False) if data.reactions_list else "[]"
    
    return content, error_msg, error_style