"""Offline read-only GPX ascent sensitivity report (Python 3.10+)."""
import argparse
import json
from math import isfinite
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET


def parse(xml):
    if re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b", xml, re.I):
        raise ValueError("DTD declarations are not supported")
    root = ET.fromstring(xml)
    ns, _, name = root.tag.rpartition("}")
    prefix = ns + "}" if ns else ""
    if name != "gpx":
        raise ValueError("Expected GPX")
    def elevation(point):
        try:
            value = float(point.findtext(prefix + "ele", ""))
            return value if isfinite(value) else None
        except ValueError:
            return None
    segments = [[elevation(p) for p in s.findall(prefix + "trkpt")]
                for t in root.findall(prefix + "trk")
                for s in t.findall(prefix + "trkseg")]
    if not any(segments):
        raise ValueError("GPX contains no track points; route and waypoint files are not supported")
    return segments


def audit(segments, thresholds=(1.0, 3.0, 5.0), block_size=100):
    thresholds = [0.0, *sorted(set(t for t in thresholds if t != 0))]
    if block_size < 1 or any(not isfinite(t) or t < 0 for t in thresholds):
        raise ValueError("Expected positive block size and finite nonnegative thresholds")
    totals = [0.0] * len(thresholds)
    blocks = []
    valid_edges = 0
    for sn, points in enumerate(segments, 1):
        for start in range(0, max(0, len(points)-1), block_size):
            stop = min(len(points)-1, start+block_size)
            gains = [0.0] * len(thresholds)
            missing = 0
            for i in range(start, stop):
                a, b = points[i], points[i+1]
                if a is None or b is None:
                    missing += 1
                    continue
                d = b-a
                if not isfinite(d):
                    missing += 1
                    continue
                valid_edges += 1
                if d > 0:
                    for j, threshold in enumerate(thresholds):
                        if d >= threshold:
                            gains[j] += d
            for i, g in enumerate(gains):
                totals[i] += g
            block = dict(segment=sn, from_point=start+1, to_point=stop+1,
                         missing_edges=missing, gain_m=[round(g, 2) for g in gains])
            if missing or gains[0] > gains[-1]:
                blocks.append(block)
    blocks.sort(key=lambda b: (b["gain_m"][0]-b["gain_m"][-1], b["missing_edges"]),
                reverse=True)
    return dict(threshold_m=thresholds, total_gain_m=[round(g, 2) for g in totals]
                if valid_edges else None, segments=len(segments),
                points=sum(map(len, segments)),
                missing_elevation_points=sum(p is None for s in segments for p in s),
                valid_edges=valid_edges, potential_edges=sum(max(0,len(s)-1) for s in segments),
                blocks_with_disagreement_or_missing=blocks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gpx", type=Path)
    parser.add_argument("--threshold", type=float, action="append", help="Repeat for multiple thresholds, in metres.")
    parser.add_argument("--block-size", type=int, default=100, help="Edges per report block.")
    args = parser.parse_args()
    try:
        result = audit(parse(args.gpx.read_text(encoding="utf-8-sig")),
                       args.threshold if args.threshold is not None else (1., 3., 5.),
                       args.block_size)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, ValueError, ET.ParseError) as error:
        parser.exit(2, f"Unable to audit input ({type(error).__name__}). Check GPX and options.\n")


if __name__ == "__main__":
    main()
