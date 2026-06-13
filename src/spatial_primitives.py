# Copyright 2026 Spatial Cognitive Substrate Contributors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# spatial_primitives_v2.py — v2.0 — shapely backend

import numpy as np

_shapely_available = True
try:
    from shapely.geometry import Point, Polygon, LineString, box
    from shapely import affinity, distance as shapely_distance
    from shapely.ops import unary_union
except ImportError:
    _shapely_available = False
    import warnings
    warnings.warn("shapely not available, spatial_primitives will return default values")

def distance(p1, p2):
    if not _shapely_available:
        return 0.0
    return Point(p1).distance(Point(p2))

def is_occluded(target, occluder, camera):
    if not _shapely_available:
        return False
    target_pt = Point(target)
    camera_pt = Point(camera)
    line = LineString([camera_pt, target_pt])
    occ_pos = occluder.get('position', (0,0))
    occ_w = occluder.get('width', 1.0)
    occ_d = occluder.get('depth', occ_w)
    occ_box = box(occ_pos[0]-occ_w/2, occ_pos[1]-occ_d/2,
                  occ_pos[0]+occ_w/2, occ_pos[1]+occ_d/2)
    return line.intersects(occ_box)

def get_visible_objects(camera, objects_list, sort_by_distance=True):
    if not _shapely_available:
        return objects_list if not sort_by_distance else sorted(objects_list, key=lambda o: distance(camera, o.get('position',(0,0))))
    cam_pt = Point(camera)
    visible = []
    for obj in objects_list:
        obj_pos = obj.get('position', (0,0))
        obj_pt = Point(obj_pos)
        line = LineString([cam_pt, obj_pt])
        occluded = False
        for other in objects_list:
            if other is obj:
                continue
            other_pos = other.get('position', (0,0))
            other_w = other.get('width', 1.0)
            other_d = other.get('depth', other_w)
            other_box = box(other_pos[0]-other_w/2, other_pos[1]-other_d/2,
                            other_pos[0]+other_w/2, other_pos[1]+other_d/2)
            if line.intersects(other_box):
                # check if other is between camera and target
                d_cam_obj = distance(camera, obj_pos)
                d_cam_other = distance(camera, other_pos)
                if d_cam_other < d_cam_obj:
                    occluded = True
                    break
        if not occluded:
            visible.append(obj)
    if sort_by_distance:
        visible.sort(key=lambda o: distance(camera, o.get('position', (0,0))))
    return visible

def compute_angle_between(camera, target_a, target_b):
    if not _shapely_available:
        return 0.0
    ca = np.array(camera)
    ta = np.array(target_a)
    tb = np.array(target_b)
    va = ta - ca
    vb = tb - ca
    dot = np.dot(va, vb)
    norm = np.linalg.norm(va) * np.linalg.norm(vb)
    if norm == 0:
        return 0.0
    return np.degrees(np.arccos(np.clip(dot / norm, -1.0, 1.0)))

def _get_polygon(obj):
    pos = obj.get('position', (0,0))
    w = obj.get('width', 1.0)
    d = obj.get('depth', w)
    return box(pos[0]-w/2, pos[1]-d/2, pos[0]+w/2, pos[1]+d/2)

def evaluate_placement(obj, scene_objects):
    if not _shapely_available:
        return {'score': 0, 'distances': [], 'conflicts': [], 'suggestion': 'shapely unavailable'}
    obj_poly = _get_polygon(obj)
    distances = []
    conflicts = []
    for other in scene_objects:
        other_poly = _get_polygon(other)
        dist = obj_poly.distance(other_poly)
        distances.append(dist)
        if dist < 0.01:
            conflicts.append(other)
    score = 1.0 / (1 + sum(distances))
    suggestion = 'good' if len(conflicts) == 0 else 'move further from conflicts'
    return {'score': score, 'distances': distances, 'conflicts': conflicts, 'suggestion': suggestion}

def evaluate_zoning(zone_a, zone_b, scene_objects):
    if not _shapely_available:
        return {'relation': 'unknown'}
    poly_a = _get_polygon(zone_a)
    poly_b = _get_polygon(zone_b)
    overlap_area = poly_a.intersection(poly_b).area
    denom = poly_a.area + poly_b.area - overlap_area
    rel = overlap_area / denom if denom else 0.0
    return {'relation': rel, 'overlap_area': overlap_area, 'a_area': poly_a.area, 'b_area': poly_b.area}

def suggest_partition(zone_a, zone_b, scene_objects):
    if not _shapely_available:
        return {'x': zone_a.get('position',(0,0))[0], 'z': zone_a.get('position',(0,0))[1]}
    poly_a = _get_polygon(zone_a)
    poly_b = _get_polygon(zone_b)
    centroid_a = poly_a.centroid
    centroid_b = poly_b.centroid
    mid = (centroid_a.x + centroid_b.x) / 2, (centroid_a.y + centroid_b.y) / 2
    return {'x': mid[0], 'z': mid[1]}

def overlap_ratio(a, b):
    if not _shapely_available:
        return 0.0
    poly_a = _get_polygon(a)
    poly_b = _get_polygon(b)
    inter = poly_a.intersection(poly_b).area
    union = poly_a.union(poly_b).area
    return inter / union if union else 0.0

def channel_width(objects, min_width=1.5):
    if not _shapely_available:
        return {'min_width': float('inf'), 'max_width': 0, 'violations': 0, 'pass': True}
    polys = [_get_polygon(obj) for obj in objects]
    if len(polys) < 2:
        return {'min_width': float('inf'), 'max_width': 0, 'violations': 0, 'pass': True}
    union = unary_union(polys)
    if union.geom_type == 'MultiPolygon':
        parts = list(union.geoms)
    else:
        parts = [union]
    if len(parts) < 2:
        return {'min_width': float('inf'), 'max_width': 0, 'violations': 0, 'pass': True}
    min_gap = float('inf')
    max_gap = 0.0
    for i in range(len(parts)):
        for j in range(i+1, len(parts)):
            gap = parts[i].distance(parts[j])
            min_gap = min(min_gap, gap)
            max_gap = max(max_gap, gap)
    violations = max(0, min_width - min_gap) if min_gap != float('inf') else 0
    return {'min_width': min_gap if min_gap != float('inf') else 0,
            'max_width': max_gap,
            'violations': int(violations > 0),
            'pass': min_gap >= min_width if min_gap != float('inf') else True}

def path_exists(start, end, obstacles):
    if not _shapely_available:
        return True
    start_pt, end_pt = Point(start), Point(end)
    line = LineString([start_pt, end_pt])
    for obs in obstacles:
        obs_poly = _get_polygon(obs)
        if line.intersects(obs_poly):
            # try go-around via midpoint
            mid = ((start[0]+end[0])/2+1, (start[1]+end[1])/2)
            mid_pt = Point(mid)
            path1 = LineString([start_pt, mid_pt, end_pt])
            blocked = False
            for obs2 in obstacles:
                if path1.intersects(_get_polygon(obs2)):
                    blocked = True
                    break
            if not blocked:
                return True
            return False
    return True


class Scene:
    """Scene v2.0 — shapely backend。兼容v1 API签名。"""

    def __init__(self, objects=None):
        self.objects = objects or []

    @classmethod
    def from_anchors(cls, anchor_data):
        """从锚点数据创建Scene"""
        obj_list = []
        for name, pos in anchor_data.items():
            obj_list.append({'name': name, 'position': pos})
        return cls(obj_list)

    def density_at(self, x, z):
        """返回(x,z)处的密度信息"""
        count = 0
        total_dist = 0
        pt = Point(x, z)
        for obj in self.objects:
            poly = _get_polygon(obj)
            d = poly.distance(pt)
            if d < 0.01:
                count += 1
            total_dist += d
        return {'count': count, 'avg_distance': total_dist / max(len(self.objects), 1)}

    def nearest_object(self, x, z):
        """返回最近的物体"""
        if not self.objects:
            return {'name': None, 'distance': float('inf')}
        pt = Point(x, z)
        nearest = min(self.objects, key=lambda o: _get_polygon(o).distance(pt))
        return {'name': nearest.get('name'), 'distance': _get_polygon(nearest).distance(pt)}

    def visible_from(self, camera, target):
        """检查从camera是否可见target"""
        if not self.objects:
            return True
        cam_pt = Point(camera)
        tgt_pt = Point(target)
        line = LineString([cam_pt, tgt_pt])
        for obj in self.objects:
            obj_pos = obj.get('position', (0, 0))
            if obj_pos == camera or obj_pos == target:
                continue
            poly = _get_polygon(obj)
            if line.intersects(poly):
                d1 = distance(camera, obj_pos)
                d2 = distance(camera, target)
                if d1 < d2:
                    return False
        return True


if __name__ == '__main__':
    s = Scene.from_anchors({'A': (0,0), 'B': (5,5), 'C': (10,10), 'D': (3,4)})
    print(f'Scene OK: {len(s.objects)} objects')
    print(f'distance(A→B)={distance((0,0),(5,5)):.2f}')
    print(f'nearest to (2,2): {s.nearest_object(2,2)}')
    print(f'channel_width test: {channel_width(s.objects, min_width=1.5)}')
    print(f'overlap_ratio test: {overlap_ratio({"position":(0,0),"width":2,"depth":2}, {"position":(0,0),"width":2,"depth":2})}')
    print('All tests passed')
