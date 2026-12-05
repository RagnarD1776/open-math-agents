#!/usr/bin/env python3
"""Validate H3 template graph fixture."""

from h3_k14_pilot import decode_graph6, encode_graph6, is_maximal_triangle_free

# H3 template from task recovery
template_g6 = r'HHO\Mag'
print(f"Template graph6: {repr(template_g6)}")

try:
    adjacency = decode_graph6(template_g6)
    print(f"✓ Decoded successfully")
    print(f"✓ Order: {len(adjacency)}")
    
    # Verify edges manually
    edges = []
    for i in range(len(adjacency)):
        for j in range(i+1, len(adjacency)):
            if (adjacency[i] >> j) & 1:
                edges.append((j, i))
    
    print(f"✓ Edge count: {len(edges)}")
    print(f"✓ Edges: {sorted(edges)}")
    
    # Verify it's maximal triangle-free
    is_mtf = is_maximal_triangle_free(adjacency)
    print(f"✓ Is maximal triangle-free: {is_mtf}")
    
    # Round-trip encode
    encoded = encode_graph6(adjacency)
    print(f"✓ Encoded: {repr(encoded)}")
    print(f"✓ Round-trip match: {encoded == template_g6}")
    
    if not is_mtf:
        print("✗ BLOCKER: Template is not maximal triangle-free!")
        exit(1)
    
    if len(adjacency) != 9:
        print("✗ BLOCKER: Template must have order 9!")
        exit(1)
        
    print("\n✓ All validations passed!")
    exit(0)
    
except Exception as e:
    import traceback
    print(f"✗ Error: {e}")
    traceback.print_exc()
    exit(1)
