"""Simple DSA capstone: delivery route optimization using a weighted graph."""

import heapq
from html import escape


# Places are graph vertices; road distances are weighted edges (in km).
GRAPH = {
    "Warehouse": {"A": 4, "B": 2},
    "A": {"Warehouse": 4, "B": 1, "C": 5},
    "B": {"Warehouse": 2, "A": 1, "C": 8, "D": 10},
    "C": {"A": 5, "B": 8, "D": 2, "E": 6},
    "D": {"B": 10, "C": 2, "E": 3},
    "E": {"C": 6, "D": 3},
}

DELIVERIES = ["A", "C", "D", "E"]

# Fixed positions keep the SVG easy to read and require no plotting package.
POSITIONS = {
    "Warehouse": (100, 180), "A": (270, 70), "B": (270, 290),
    "C": (470, 70), "D": (470, 290), "E": (670, 180),
}


def shortest_paths(graph, start):
    """Dijkstra's algorithm: return shortest distances and previous vertices."""
    distances = {place: float("inf") for place in graph}
    previous = {place: None for place in graph}
    distances[start] = 0
    queue = [(0, start)]

    while queue:
        distance, place = heapq.heappop(queue)
        if distance != distances[place]:
            continue
        for neighbor, road_distance in graph[place].items():
            new_distance = distance + road_distance
            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                previous[neighbor] = place
                heapq.heappush(queue, (new_distance, neighbor))
    return distances, previous


def recover_path(previous, destination):
    """Follow previous links backwards to rebuild a shortest path."""
    path = []
    place = destination
    while place is not None:
        path.append(place)
        place = previous[place]
    return list(reversed(path))


def greedy_schedule(graph, deliveries):
    """Visit the nearest unserved delivery next, then return to the warehouse."""
    current = "Warehouse"
    remaining = set(deliveries)
    route = [current]
    total_distance = 0

    while remaining:
        distances, previous = shortest_paths(graph, current)
        next_stop = min(remaining, key=lambda stop: distances[stop])
        leg = recover_path(previous, next_stop)
        total_distance += distances[next_stop]
        route.extend(leg[1:])
        remaining.remove(next_stop)
        current = next_stop

    distances, previous = shortest_paths(graph, current)
    home_leg = recover_path(previous, "Warehouse")
    total_distance += distances["Warehouse"]
    route.extend(home_leg[1:])
    return route, total_distance


def make_svg(route, total_distance, filename="route_visualization.svg"):
    """Write a self-contained SVG showing roads, the route, and metrics."""
    route_edges = set(zip(route, route[1:]))
    route_edges |= {(right, left) for left, right in route_edges}
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="410" viewBox="0 0 800 410">',
        '<rect width="100%" height="100%" fill="#f8fafc"/>',
        '<text x="30" y="32" font-family="Arial" font-size="21" font-weight="bold" fill="#172554">Delivery route and performance</text>',
    ]
    for place, roads in GRAPH.items():
        for neighbor, distance in roads.items():
            if place > neighbor:  # Draw each undirected road once.
                continue
            x1, y1 = POSITIONS[place]
            x2, y2 = POSITIONS[neighbor]
            active = (place, neighbor) in route_edges
            color = "#e4572e" if active else "#94a3b8"
            width = 5 if active else 2
            parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>')
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            parts.append(f'<rect x="{mx-14}" y="{my-12}" width="28" height="20" rx="5" fill="white"/>')
            parts.append(f'<text x="{mx}" y="{my+3}" text-anchor="middle" font-family="Arial" font-size="13" fill="#334155">{distance}</text>')
    for place, (x, y) in POSITIONS.items():
        fill = "#2563eb" if place == "Warehouse" else ("#f97316" if place in DELIVERIES else "#64748b")
        parts.append(f'<circle cx="{x}" cy="{y}" r="25" fill="{fill}"/>')
        parts.append(f'<text x="{x}" y="{y+5}" text-anchor="middle" font-family="Arial" font-size="12" font-weight="bold" fill="white">{escape(place)}</text>')
    route_text = " -> ".join(route)
    parts.append(f'<text x="30" y="365" font-family="Arial" font-size="15" fill="#172554">Greedy route: {escape(route_text)}</text>')
    parts.append(f'<text x="30" y="390" font-family="Arial" font-size="15" fill="#172554">Deliveries: {len(DELIVERIES)}    Total distance: {total_distance} km</text>')
    parts.append('</svg>')
    with open(filename, "w", encoding="utf-8") as svg_file:
        svg_file.write("\n".join(parts))


def main():
    route, total_distance = greedy_schedule(GRAPH, DELIVERIES)
    print("DELIVERY ROUTE OPTIMIZER")
    print("Required delivery locations:", ", ".join(DELIVERIES))
    print("Greedy road route:", " -> ".join(route))
    print("Number of deliveries:", len(DELIVERIES))
    print("Total distance:", total_distance, "km")
    print("Method: Dijkstra shortest paths + nearest-next greedy scheduling")
    make_svg(route, total_distance)
    print("Visualization saved as route_visualization.svg")


if __name__ == "__main__":
    main()
