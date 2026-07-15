import json
from collections import defaultdict
import os

TUBES_STORAGE_FILE = 'chembot/inputs/tubes_storage.json'
REACTORS_FILE = 'chembot/inputs/reactor.json'
REACTIONS_FILE = 'chembot/inputs/reactions.json'
METHODS_FILE = 'chembot/inputs/chromatograph_methods.json'

# --- ХРАНИЛИЩЕ И РЕАКТОРЫ ---
def load_tubes_storage():
    with open(TUBES_STORAGE_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    sd = {}
    for item in data:
        slot = item.get('slot_id')
        if slot:
            if 'value' in item and item['value'] == 'available':
                sd[slot] = {'type': 'available', 'data': None}
            else:
                sd[slot] = {'type': 'substance', 'data': item}
    return sd

def save_tubes_storage(sd):
    output = []
    for slot_id, info in sd.items():
        if info['type'] == 'available':
            output.append({"storage_id": 1, "slot_id": slot_id, "value": "available"})
        elif info['type'] == 'substance':
            item = info['data'].copy()
            item['slot_id'] = slot_id
            item['storage_id'] = 1
            output.append(item)
    with open(TUBES_STORAGE_FILE, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=4)

storage_dict = load_tubes_storage()

with open(REACTORS_FILE, 'r', encoding='utf-8') as f:
    reactor_data = json.load(f)

reactor_dict = defaultdict(dict)
for item in reactor_data:
    zone = item['zone_id']
    slot = item['slot_id']
    reactor_dict[zone][slot] = item['value']

def save_reactor_to_file():
    output = []
    for zone_id in [1, 2, 3]:
        for slot_id in sorted(reactor_dict[zone_id].keys()):
            output.append({
                "zone_id": zone_id,
                "slot_id": slot_id,
                "value": "available"
            })
    with open(REACTORS_FILE, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=4)

# --- РЕАКЦИИ И МЕТОДИКИ ---
def load_reactions():
    if not os.path.exists(REACTIONS_FILE):
        return []
    with open(REACTIONS_FILE, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_reactions(reactions):
    with open(REACTIONS_FILE, 'w', encoding='utf-8') as f:
        json.dump(reactions, f, indent=2, ensure_ascii=False)

def load_methods():
    methods_options = [{"label": "Не выбрано", "value": None, "disabled": True}]
    if os.path.exists(METHODS_FILE):
        with open(METHODS_FILE, 'r', encoding='utf-8') as f:
            try:
                methods_data = json.load(f)
                for method in methods_data:
                    methods_options.append({"label": method["name"], "value": method["name"]})
            except json.JSONDecodeError:
                pass
    return methods_options

reactions_list = load_reactions()
methods_options = load_methods()