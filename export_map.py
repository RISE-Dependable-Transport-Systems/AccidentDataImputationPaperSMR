import requests

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
HEADERS = {"User-Agent": "OSM-Query-Script"}

def get_street_way_ids(street_name, city):
    query = f"""
    [out:json];
    area[name="{city}"]->.searchArea;
    way["name"="{street_name}"](area.searchArea);
    out ids;
    """
    response = requests.get(OVERPASS_URL, params={"data": query}, headers=HEADERS)

    if response.status_code == 200 and response.json().get("elements"):
        return [way["id"] for way in response.json()["elements"]]
    
    print(f"No OSM way IDs found for {street_name}.")
    return None

def get_street_nodes(way_ids):
    if not way_ids:
        return None
    
    way_id_query = "".join(f"way({way_id});" for way_id in way_ids)

    query = f"""
    [out:json];
    ({way_id_query});
    node(w);
    out;
    """
    response = requests.get(OVERPASS_URL, params={"data": query}, headers=HEADERS)

    if response.status_code == 200 and response.json().get("elements"):
        return {node["id"]: (node["lat"], node["lon"]) for node in response.json()["elements"]}
    
    return None

def find_intersection(street1, street2, city):
    way_ids_1 = get_street_way_ids(street1, city)
    way_ids_2 = get_street_way_ids(street2, city)

    if not way_ids_1 or not way_ids_2:
        return None

    nodes_1 = get_street_nodes(way_ids_1)
    nodes_2 = get_street_nodes(way_ids_2)

    if not nodes_1 or not nodes_2:
        print("No nodes found for streets.")
        return None

    common_nodes = set(nodes_1.keys()).intersection(set(nodes_2.keys()))

    if common_nodes:
        node_id = list(common_nodes)[0]  
        return nodes_1[node_id] 

    print(f"No intersection found for {street1} & {street2}.")
    return None

def get_osm_data(lat, lon):
    query = f"""
    [out:xml][timeout:25];
    (
        way["highway"](around:100,{lat},{lon}); 
        relation["highway"](around:100,{lat},{lon}); 
    );
    (._;>;);
    out meta;
    """
    response = requests.get(OVERPASS_URL, params={"data": query}, headers=HEADERS)

    if response.status_code == 200:
        return response.text
    else:
        print("Error: Could not fetch OSM data.")
        return None

def save_osm_data(osm_data, filename):
    with open(filename, "w", encoding="utf-8") as f:
        f.write(osm_data)
    print(f"OSM data saved to: {filename}")

def run_query(search_type, street1=None, street2=None, city=None, lat=None, lon=None):
    if search_type == "intersection" and street1 and street2 and city:
        intersection = find_intersection(street1, street2, city)
        if intersection:
            lat, lon = intersection
            print(f"Intersection found at: {lat}, {lon}")
            osm_data = get_osm_data(lat, lon)
            if osm_data:
                save_osm_data(osm_data, f"intersection_{street1}_{street2}.osm".replace(" ", "_"))
    elif search_type == "coordinates" and lat and lon:
        osm_data = get_osm_data(lat, lon)
        if osm_data:
            save_osm_data(osm_data, f"location_{lat}_{lon}.osm")
    else:
        print("Invalid parameters for the selected search type.")

# find intersection
run_query(search_type="intersection", street1="Toredalsgatan", street2="Skänningegatan", city="Hisingen")

# use coordinates
#run_query(search_type="coordinates", lat="57.723504", lon="11.916331")
