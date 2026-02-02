"""
Routing Cycle Detector
Finds the longest routing cycle in a claims routing file.
"""

import sys
from collections import defaultdict


def parse_line(line):
    """
    Parse a single line into its components.
    Format: source|destination|claim_id|status_code
    """
    parts = line.strip().split('|')
    if len(parts) != 4:
        return None
    
    source, destination, claim_id, status_code = parts
    return source, destination, claim_id, status_code


def find_cycle_length(routing_map, start_node):
    """
    Follow the routing chain from start_node.
    If we return to start_node, that's a cycle.
    Returns the cycle length, or 0 if no cycle.
    
    Example:
        routing_map = {"Epic": "Availity", "Availity": "Optum", "Optum": "Epic"}
        start_node = "Epic"
        
        We follow: Epic → Availity → Optum → Epic (back to start!)
        Return 3 (three hops)
    """
    visited = set()
    current = start_node
    hops = 0
    
    while True:
        # Where does current node route to?
        if current not in routing_map:
            # Dead end - no cycle from this start
            return 0
        
        next_node = routing_map[current]
        hops += 1
        
        # Did we complete a cycle back to start?
        if next_node == start_node:
            return hops
        
        # Did we hit a node we've seen before (but not start)?
        # That means we're in a cycle that doesn't include start_node
        if next_node in visited:
            return 0
        
        visited.add(current)
        current = next_node
        
        # Safety: if we've done more hops than nodes, something's wrong
        if hops > len(routing_map) + 1:
            return 0


def find_longest_cycle_in_group(edges):
    """
    Given a list of (source, destination) edges for one claim_id+status_code,
    build the routing map and find the longest cycle.
    
    Returns the cycle length (0 if no cycle).
    """
    # Build routing map: source → destination
    routing_map = {}
    for source, dest in edges:
        routing_map[source] = dest  # Simple version: one dest per source
    
    # Try starting from each node and see if we find a cycle
    longest = 0
    for start_node in routing_map:
        cycle_len = find_cycle_length(routing_map, start_node)
        if cycle_len > longest:
            longest = cycle_len
    
    return longest


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 my_solution.py <input_file>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    
    # Step 1: Stream the file and group edges by (claim_id, status_code)
    # Using defaultdict to collect all edges for each group
    groups = defaultdict(list)
    
    with open(input_file, 'r') as f:
        for line in f:
            parsed = parse_line(line)
            if parsed is None:
                continue
            
            source, destination, claim_id, status_code = parsed
            key = (claim_id, status_code)
            groups[key].append((source, destination))
    
    # Step 2: Find the longest cycle across all groups
    best_claim_id = None
    best_status_code = None
    best_length = 0
    
    for (claim_id, status_code), edges in groups.items():
        cycle_length = find_longest_cycle_in_group(edges)
        
        if cycle_length > best_length:
            best_length = cycle_length
            best_claim_id = claim_id
            best_status_code = status_code
    
    # Step 3: Output the result
    if best_length > 0:
        print(f"{best_claim_id},{best_status_code},{best_length}")
    else:
        print("No cycles found")


if __name__ == "__main__":
    main()