import requests

def get_type_info(type_id: int) -> dict:
    """
    Fetches item type information from the ESI API.
    Returns a dictionary with name, description, and category_id.
    """
    url = f"https://esi.evetech.net/latest/universe/types/{type_id}/"
    try:
        response = requests.get(url, params={"language": "en-us"})
        response.raise_for_status()
        data = response.json()
        # The ESI API returns group_id, which we can use as category_id
        return {
            "name": data.get("name", f"Unknown TypeID {type_id}"),
            "description": data.get("description", ""),
            "category_id": data.get("group_id"),
        }
    except requests.exceptions.HTTPError as e:
        print(f"Could not fetch type info for {type_id} from ESI: {e}")
        return {}