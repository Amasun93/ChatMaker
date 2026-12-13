#!/usr/bin/env python3
"""Pure-stdlib STL manifold, connected-component, and bed-envelope checker."""

from __future__ import annotations

import argparse
import json
import math
import os
import struct
import sys
from collections import defaultdict, deque


def _quantize(v: tuple[float, float, float], tol: float) -> tuple[int, int, int]:
    return (round(v[0] / tol), round(v[1] / tol), round(v[2] / tol))


def _load_binary_stl(data: bytes) -> list[tuple[tuple[float, float, float], ...]]:
    tri_count = struct.unpack_from("<I", data, 80)[0]
    expected_len = 84 + tri_count * 50
    if len(data) != expected_len:
        raise ValueError(f"Binary STL length mismatch: got {len(data)}, expected {expected_len}")
    tris: list[tuple[tuple[float, float, float], ...]] = []
    offset = 84
    for _ in range(tri_count):
        vals = struct.unpack_from("<12fH", data, offset)
        offset += 50
        v0 = (vals[3], vals[4], vals[5])
        v1 = (vals[6], vals[7], vals[8])
        v2 = (vals[9], vals[10], vals[11])
        tris.append((v0, v1, v2))
    return tris


def _load_ascii_stl(text: str) -> list[tuple[tuple[float, float, float], ...]]:
    tris: list[tuple[tuple[float, float, float], ...]] = []
    verts: list[tuple[float, float, float]] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.startswith("vertex "):
            parts = line.split()
            if len(parts) >= 4:
                verts.append((float(parts[1]), float(parts[2]), float(parts[3])))
                if len(verts) == 3:
                    tris.append((verts[0], verts[1], verts[2]))
                    verts = []
    if not tris:
        raise ValueError("ASCII STL contained zero triangles")
    return tris


def load_stl(path: str) -> tuple[str, list[tuple[tuple[float, float, float], ...]]]:
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) >= 84:
        tri_count = struct.unpack_from("<I", data, 80)[0]
        if 84 + tri_count * 50 == len(data):
            return "binary", _load_binary_stl(data)
    text = data.decode("utf-8", errors="replace")
    if "solid" in text[:256] and "vertex" in text:
        return "ascii", _load_ascii_stl(text)
    raise ValueError(f"Unrecognized or truncated STL file: {path}")


def _signed_tet_volume(
    v0: tuple[float, float, float],
    v1: tuple[float, float, float],
    v2: tuple[float, float, float],
) -> float:
    return (
        v0[0] * (v1[1] * v2[2] - v1[2] * v2[1])
        - v0[1] * (v1[0] * v2[2] - v1[2] * v2[0])
        + v0[2] * (v1[0] * v2[1] - v1[1] * v2[0])
    ) / 6.0


def analyze_stl(path: str, tol: float = 1e-4) -> dict:
    fmt, tris = load_stl(path)
    if not tris:
        return {
            "path": path,
            "format": fmt,
            "triangles": 0,
            "is_manifold": False,
            "error": "empty mesh",
        }

    min_x = min_y = min_z = math.inf
    max_x = max_y = max_z = -math.inf

    vert_map: dict[tuple[int, int, int], int] = {}
    edge_tris: dict[tuple[int, int], list[int]] = defaultdict(list)
    directed_counts: dict[tuple[int, int], int] = defaultdict(int)
    degenerate = 0
    total_volume = 0.0

    def get_vid(pt: tuple[float, float, float]) -> int:
        key = _quantize(pt, tol)
        vid = vert_map.get(key)
        if vid is None:
            vid = len(vert_map)
            vert_map[key] = vid
        return vid

    tri_edges: list[list[tuple[int, int]]] = []

    for idx, (v0, v1, v2) in enumerate(tris):
        for v in (v0, v1, v2):
            min_x = min(min_x, v[0])
            min_y = min(min_y, v[1])
            min_z = min(min_z, v[2])
            max_x = max(max_x, v[0])
            max_y = max(max_y, v[1])
            max_z = max(max_z, v[2])

        total_volume += _signed_tet_volume(v0, v1, v2)
        i0, i1, i2 = get_vid(v0), get_vid(v1), get_vid(v2)
        if i0 == i1 or i1 == i2 or i2 == i0:
            degenerate += 1
            tri_edges.append([])
            continue

        edges_here: list[tuple[int, int]] = []
        for a, b in ((i0, i1), (i1, i2), (i2, i0)):
            directed_counts[(a, b)] += 1
            ekey = (a, b) if a < b else (b, a)
            edge_tris[ekey].append(idx)
            edges_here.append(ekey)
        tri_edges.append(edges_here)

    open_edges = 0
    non_manifold_edges = 0
    winding_mismatch_edges = 0

    for ekey, tlist in edge_tris.items():
        cnt = len(tlist)
        if cnt == 1:
            open_edges += 1
        elif cnt == 2:
            a, b = ekey
            if not (directed_counts.get((a, b), 0) == 1 and directed_counts.get((b, a), 0) == 1):
                winding_mismatch_edges += 1
        else:
            non_manifold_edges += 1

    # Connected components via shared triangle edges
    visited = [False] * len(tris)
    components = 0
    component_sizes: list[int] = []
    for start in range(len(tris)):
        if visited[start] or not tri_edges[start]:
            continue
        components += 1
        q = deque([start])
        visited[start] = True
        size = 0
        while q:
            cur = q.popleft()
            size += 1
            for ekey in tri_edges[cur]:
                for nxt in edge_tris[ekey]:
                    if not visited[nxt]:
                        visited[nxt] = True
                        q.append(nxt)
        component_sizes.append(size)

    component_sizes.sort(reverse=True)
    is_manifold = open_edges == 0 and non_manifold_edges == 0 and degenerate == 0

    return {
        "path": os.path.abspath(path),
        "format": fmt,
        "triangles": len(tris),
        "unique_vertices": len(vert_map),
        "degenerate_triangles": degenerate,
        "open_edges": open_edges,
        "non_manifold_edges": non_manifold_edges,
        "winding_mismatch_edges": winding_mismatch_edges,
        "connected_components": components,
        "component_triangle_counts": component_sizes,
        "is_manifold": is_manifold,
        "volume_cm3": round(abs(total_volume) / 1000.0, 3),
        "bounds_mm": {
            "min": [round(min_x, 3), round(min_y, 3), round(min_z, 3)],
            "max": [round(max_x, 3), round(max_y, 3), round(max_z, 3)],
            "size": [
                round(max_x - min_x, 3),
                round(max_y - min_y, 3),
                round(max_z - min_z, 3),
            ],
        },
    }


def parse_bed(spec: str) -> tuple[float, float, float]:
    parts = spec.lower().replace("×", "x").split("x")
    if len(parts) != 3:
        raise argparse.ArgumentTypeError("Expected WxDxH in mm, e.g. 256x256x250")
    return (float(parts[0]), float(parts[1]), float(parts[2]))


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify STL manifoldness, bed fit, and Z=0 seating.")
    parser.add_argument("stl", help="Path to binary or ASCII STL file")
    parser.add_argument("--tol", type=float, default=1e-4, help="Vertex welding tolerance in mm (default 1e-4)")
    parser.add_argument("--expected-components", type=int, default=None, help="Fail if connected component count differs")
    parser.add_argument("--max-bed", type=parse_bed, default=None, help="Maximum bed envelope WxDxH in mm")
    parser.add_argument("--max-min-z-offset", type=float, default=0.05, help="Allowed |minZ| tolerance from 0 mm")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    res = analyze_stl(args.stl, tol=args.tol)
    failures: list[str] = []

    if not res.get("is_manifold"):
        failures.append(
            f"non-manifold mesh (open={res.get('open_edges')}, non_manifold={res.get('non_manifold_edges')}, degenerate={res.get('degenerate_triangles')})"
        )
    if args.expected_components is not None and res["connected_components"] != args.expected_components:
        failures.append(
            f"connected_components={res['connected_components']} != expected {args.expected_components}"
        )
    min_z = res["bounds_mm"]["min"][2]
    if abs(min_z) > args.max_min_z_offset:
        failures.append(f"minZ={min_z} mm exceeds |{args.max_min_z_offset}| mm bed-seating tolerance")
    if args.max_bed is not None:
        sx, sy, sz = res["bounds_mm"]["size"]
        bx, by, bz = args.max_bed
        if sx > bx + 1e-3 or sy > by + 1e-3 or sz > bz + 1e-3:
            failures.append(f"size {sx}x{sy}x{sz} mm exceeds bed {bx}x{by}x{bz} mm")

    res["passed"] = len(failures) == 0
    res["failures"] = failures

    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        sx, sy, sz = res["bounds_mm"]["size"]
        print(
            f"[STL QA] {os.path.basename(args.stl)} ({res['format']}, {res['triangles']} tris): "
            f"manifold={res['is_manifold']} open={res['open_edges']} non_manifold={res['non_manifold_edges']} "
            f"comps={res['connected_components']} minZ={min_z}mm size={sx}x{sy}x{sz}mm vol={res['volume_cm3']}cm3"
        )
        if failures:
            for item in failures:
                print(f"  FAIL: {item}", file=sys.stderr)
        else:
            print("  PASS")

    return 0 if res["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
