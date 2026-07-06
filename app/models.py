from typing import List, Dict, Optional

_inventory: List[Dict] = []
_next_id = 1


def list_items() -> List[Dict]:
    return list(_inventory)


def get_item(item_id: int) -> Optional[Dict]:
    for it in _inventory:
        if it['id'] == item_id:
            return it
    return None


def add_item(data: Dict) -> Dict:
    global _next_id
    item = dict(data)
    item['id'] = _next_id
    _next_id += 1
    _inventory.append(item)
    return item


def update_item(item_id: int, data: Dict) -> Optional[Dict]:
    item = get_item(item_id)
    if not item:
        return None
    item.update(data)
    return item


def delete_item(item_id: int) -> bool:
    global _inventory
    before = len(_inventory)
    _inventory = [it for it in _inventory if it['id'] != item_id]
    return len(_inventory) < before


def clear_inventory():
    global _inventory, _next_id
    _inventory = []
    _next_id = 1
