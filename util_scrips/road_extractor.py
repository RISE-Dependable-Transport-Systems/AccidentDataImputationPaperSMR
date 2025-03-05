import shutil
import xml.etree.cElementTree as ET
import re
import argparse

roads_to_remove = []
ids_of_removed = []
roads_to_keep = set()
junctions_to_keep = set()

def main():
    parser = argparse.ArgumentParser(description="OpenDrive road extractor")

    parser.add_argument("-p", "--path", help="The path to the OpenDrive file", required=True)
    parser.add_argument("-o", "--output", help="The output file path", default="./output.xodr")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-s", "--street", nargs="+", help="The streets to include. e.g. -s 'steet 1' 'street 2'")
    group.add_argument("-r", "--remove", nargs="+", help="Specifically remove roads by ID, using this will bypass the street flag. e.g. 1 43 22")


    args = parser.parse_args()
    path = str(args.path)
    output = str(args.output)
    if(shutil.copy(path, output)):
        print("File successfully copied")

    tree = ET.parse(output)
    root = tree.getroot()

    if args.remove:
        ids_to_remove = list(args.remove)
        print("Id's of interest: ", ids_to_remove)
        #mark_ids(ids_to_remove, root)
    else:
        roads_list = list(args.street)
        print("Roads of interest: ", roads_list)
        mark_road_links(root, roads_list)
        if mark_roads(root, roads_list):
            mark_road_junctions(root)
            clean_junctions(root)
            remove_junction_ref(root)

    remove_marked(root, tree, output)

def mark_road_links(root, roads_list):
    for road in root.findall("road"):
        road_name = road.get("name")
        if road_name in roads_list:
            link = road.find("link")
            pred = link.find("predecessor")
            succ = link.find("successor")
            if pred.get("elementType") == "junction":
                junctions_to_keep.add(pred.get("elementId"))
            elif pred.get("elementType") == "road":
                roads_to_keep.add(pred.get("elementId"))
            if succ.get("elementType") == "junction":
                junctions_to_keep.add(succ.get("elementId"))
            elif succ.get("elementType") == "road":
                roads_to_keep.add(succ.get("elementId"))
 
def mark_roads(root, roads_list) -> bool:
    for road in root.findall("road"): 
        road_name = road.get("name")
        if road_name and road_name not in roads_list and "Junction" not in road_name and road.get("id") not in roads_to_keep:
            roads_to_remove.append(road)
            ids_of_removed.append(road.get("id"))
            print("Road marked for removal:", road_name)
        elif road_name in roads_list:
            roads_to_keep.add(road.get("id"))
    return True if roads_to_keep.__len__() > 0 else False

def mark_road_junctions(root) -> None:
    for road in root.findall("road"): 
        road_name = road.get("name")
        if road_name and "Junction" in road_name:
            link = road.find("link")
            pred = link.find("predecessor")
            succ = link.find("successor")
            succ_id = succ.get("elementId")
            pred_id = pred.get("elementId")

            if succ_id not in roads_to_keep and pred_id not in roads_to_keep:
                roads_to_remove.append(road)
                ids_of_removed.append(road.get("id"))
                print("Road-junction marked for removal:", road_name)
            else:
                if pred_id in ids_of_removed:
                    link.remove(pred)
                    print("Removed pred", pred.get("elementId"), "from road", road.get("id"))
                if succ_id in ids_of_removed:
                    link.remove(succ)
                    print("Removed succ", succ.get("elementId"), "from road", road.get("id"))

def clean_junctions(root):
    for junction in root.findall("junction"):
        junction_name = junction.get("name")
        connections_to_remove = []

        for connection in junction.findall("connection"):
            incoming = connection.get("incomingRoad")
            connecting = connection.get("connectingRoad")

            if incoming in ids_of_removed or connecting in ids_of_removed:
                connections_to_remove.append(connection)

        for connection in connections_to_remove:
            junction.remove(connection)
            print(f"Removed connection {connection.get('id')} from junction {junction_name}")

        if not junction.findall("connection"):
            ids_of_removed.append(junction.get("id"))
            root.remove(junction)
            print(f"Removed empty junction: {junction_name}")

""" def mark_ids(ids_to_remove, root) -> None:
    for id in ids_to_remove:
        element = root.find(f".//road[@id='{id}']")
        if element is not None:
            roads_to_remove.append(element)
            print("Element marked for removal:", element.get("name")) """

def remove_junction_ref(root):
    for element in root.findall("road"):
        if ids_of_removed.__contains__(element.get("junction")):
            print("Setting", element.get("junction"), "to -1")
            element.set("junction", "-1")

def remove_marked(root, tree, output) -> None:
    if roads_to_remove.__len__() > 0:
        for road in roads_to_remove:
            root.remove(road)
        print("All roads and junctions marked for removal have been removed")

        tree.write(output, encoding="utf-8", xml_declaration=True)
        print("Modified OpenDRIVE file saved as", output)

if __name__ == '__main__':
    main()