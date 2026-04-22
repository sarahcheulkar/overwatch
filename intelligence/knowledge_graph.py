"""
OVERWATCH — Temporal Knowledge Graph
Dynamic knowledge graph tracking entities, relationships,
and temporal evolution of detected objects and events.
"""

import networkx as nx
import numpy as np
import json
from datetime import datetime, timedelta
from collections import defaultdict
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import (
    ENTITY_TYPES, RELATION_TYPES, GRAPH_MAX_NODES,
    GRAPH_MAX_EDGES, KNOWLEDGE_BASE_DIR
)


class TemporalKnowledgeGraph:
    """Dynamic knowledge graph with temporal tracking."""

    def __init__(self):
        self.graph = nx.DiGraph()
        self.entity_counter = 0
        self.event_log = []
        self.temporal_snapshots = []

    def add_entity(self, entity_type, properties, timestamp=None):
        """Add an entity node to the graph."""
        if self.graph.number_of_nodes() >= GRAPH_MAX_NODES:
            self._prune_graph()

        self.entity_counter += 1
        node_id = f"{entity_type}_{self.entity_counter}"
        ts = timestamp or datetime.now().isoformat()

        self.graph.add_node(node_id, **{
            "type": entity_type,
            "created_at": ts,
            "last_updated": ts,
            "status": "active",
            **properties
        })

        self.event_log.append({
            "event": "entity_created",
            "entity_id": node_id,
            "type": entity_type,
            "timestamp": ts
        })

        return node_id

    def add_relation(self, source_id, target_id, relation_type,
                     properties=None, timestamp=None):
        """Add a directed relationship between entities."""
        if source_id not in self.graph or target_id not in self.graph:
            return None

        if self.graph.number_of_edges() >= GRAPH_MAX_EDGES:
            self._prune_edges()

        ts = timestamp or datetime.now().isoformat()
        props = properties or {}

        self.graph.add_edge(source_id, target_id, **{
            "relation": relation_type,
            "created_at": ts,
            "weight": props.get("weight", 1.0),
            **props
        })

        return (source_id, target_id)

    def update_entity(self, entity_id, properties, timestamp=None):
        """Update an entity's properties."""
        if entity_id not in self.graph:
            return False

        ts = timestamp or datetime.now().isoformat()
        self.graph.nodes[entity_id].update(properties)
        self.graph.nodes[entity_id]["last_updated"] = ts

        self.event_log.append({
            "event": "entity_updated",
            "entity_id": entity_id,
            "timestamp": ts,
            "changes": list(properties.keys())
        })

        return True

    def mark_disappeared(self, entity_id, timestamp=None):
        """Mark an entity as disappeared."""
        ts = timestamp or datetime.now().isoformat()
        return self.update_entity(entity_id, {
            "status": "disappeared",
            "disappeared_at": ts
        }, ts)

    def ingest_detections(self, detections, region_id, timestamp=None):
        """Ingest detection results into the knowledge graph."""
        ts = timestamp or datetime.now().isoformat()
        created_entities = []

        for det in detections:
            entity_type = self._map_detection_to_entity(det.get("class_name", ""))

            properties = {
                "class_name": det.get("class_name", "unknown"),
                "confidence": det.get("confidence", 0),
                "bbox": det.get("bbox", []),
                "center": det.get("center", [0, 0]),
                "region_id": region_id,
                "source": "object_detection"
            }

            entity_id = self.add_entity(entity_type, properties, ts)
            created_entities.append(entity_id)

        # Create proximity relationships
        for i in range(len(created_entities)):
            for j in range(i + 1, len(created_entities)):
                e1 = created_entities[i]
                e2 = created_entities[j]

                c1 = np.array(self.graph.nodes[e1].get("center", [0, 0]))
                c2 = np.array(self.graph.nodes[e2].get("center", [0, 0]))
                dist = float(np.linalg.norm(c1 - c2))

                if dist < 50:
                    self.add_relation(e1, e2, "near", {
                        "distance": round(dist, 1)
                    }, ts)

        return created_entities

    def ingest_changes(self, changes, region_id, timestamp=None):
        """Ingest change detection results."""
        ts = timestamp or datetime.now().isoformat()

        for change in changes:
            change_type = change.get("type", "unknown")
            severity = change.get("severity", 0.5)

            entity_id = self.add_entity("event", {
                "event_type": change_type,
                "severity": severity,
                "bbox": change.get("bbox", []),
                "region_id": region_id,
                "source": "change_detection",
                "is_anomaly": change.get("is_anomaly", False)
            }, ts)

            # Link to nearby entities
            for node in list(self.graph.nodes):
                if node == entity_id:
                    continue
                node_data = self.graph.nodes[node]
                if node_data.get("region_id") == region_id:
                    node_center = np.array(node_data.get("center", [0, 0]))
                    change_center = np.array(change.get("bbox", [0, 0, 0, 0])[:2])
                    if np.linalg.norm(node_center - change_center) < 80:
                        self.add_relation(entity_id, node, "changed_to", {
                            "change_type": change_type
                        }, ts)

    def ingest_anomalies(self, anomaly_result, region_id, timestamp=None):
        """Ingest anomaly detection results."""
        ts = timestamp or datetime.now().isoformat()

        if anomaly_result.get("is_anomaly"):
            entity_id = self.add_entity("event", {
                "event_type": anomaly_result.get("anomaly_type", "unknown"),
                "severity": anomaly_result.get("ensemble_score", 0),
                "region_id": region_id,
                "source": "anomaly_detection",
                "is_anomaly": True,
                "details": {
                    "vae_score": anomaly_result.get("vae_recon_error", 0),
                    "forest_score": anomaly_result.get("isolation_forest_score", 0)
                }
            }, ts)

            for region in anomaly_result.get("anomalous_regions", [])[:5]:
                sub_entity = self.add_entity("event", {
                    "event_type": "anomalous_region",
                    "bbox": region.get("bbox", []),
                    "severity": region.get("mean_error", 0),
                    "region_id": region_id,
                    "source": "anomaly_detection"
                }, ts)
                self.add_relation(entity_id, sub_entity, "part_of", {}, ts)

    def query_entities(self, entity_type=None, region_id=None,
                       status=None, min_confidence=None):
        """Query entities with filters."""
        results = []

        for node_id in self.graph.nodes:
            data = self.graph.nodes[node_id]

            if entity_type and data.get("type") != entity_type:
                continue
            if region_id and data.get("region_id") != region_id:
                continue
            if status and data.get("status") != status:
                continue
            if min_confidence and data.get("confidence", 0) < min_confidence:
                continue

            results.append({"id": node_id, **data})

        return results

    def query_subgraph(self, center_entity, depth=2):
        """Get subgraph around a central entity."""
        if center_entity not in self.graph:
            return {"nodes": [], "edges": []}

        # BFS to find neighbors
        nodes = {center_entity}
        frontier = {center_entity}

        for _ in range(depth):
            new_frontier = set()
            for node in frontier:
                for neighbor in self.graph.predecessors(node):
                    new_frontier.add(neighbor)
                for neighbor in self.graph.successors(node):
                    new_frontier.add(neighbor)
            nodes |= new_frontier
            frontier = new_frontier

        # Extract subgraph
        subgraph = self.graph.subgraph(nodes)

        node_list = [{"id": n, **dict(subgraph.nodes[n])}
                     for n in subgraph.nodes]
        edge_list = [{"source": u, "target": v, **dict(subgraph.edges[u, v])}
                     for u, v in subgraph.edges]

        return {"nodes": node_list, "edges": edge_list}

    def find_patterns(self):
        """Find significant patterns in the knowledge graph."""
        patterns = []

        # Cluster formation pattern
        components = list(nx.weakly_connected_components(self.graph))
        large_components = [c for c in components if len(c) > 5]
        if large_components:
            patterns.append({
                "pattern": "entity_clustering",
                "description": f"Found {len(large_components)} significant entity clusters",
                "largest_cluster_size": max(len(c) for c in large_components),
                "significance": min(len(large_components) * 0.2, 1.0)
            })

        # Anomaly concentration
        anomaly_nodes = [n for n in self.graph.nodes
                        if self.graph.nodes[n].get("is_anomaly")]
        if len(anomaly_nodes) > 3:
            patterns.append({
                "pattern": "anomaly_concentration",
                "description": f"{len(anomaly_nodes)} anomalies detected in graph",
                "count": len(anomaly_nodes),
                "significance": min(len(anomaly_nodes) * 0.15, 1.0)
            })

        # Hub entities (high degree)
        if self.graph.number_of_nodes() > 0:
            degrees = dict(self.graph.degree())
            max_degree = max(degrees.values()) if degrees else 0
            hubs = [n for n, d in degrees.items() if d > max(max_degree * 0.5, 3)]
            if hubs:
                patterns.append({
                    "pattern": "hub_entities",
                    "description": f"Found {len(hubs)} hub entities with high connectivity",
                    "hubs": hubs[:5],
                    "significance": min(len(hubs) * 0.2, 1.0)
                })

        # Temporal patterns
        recent_events = [n for n in self.graph.nodes
                        if self.graph.nodes[n].get("type") == "event"]
        if len(recent_events) > 5:
            event_types = defaultdict(int)
            for e in recent_events:
                et = self.graph.nodes[e].get("event_type", "unknown")
                event_types[et] += 1

            dominant_event = max(event_types, key=event_types.get)
            patterns.append({
                "pattern": "dominant_event_type",
                "description": f"'{dominant_event}' is the most frequent event ({event_types[dominant_event]} occurrences)",
                "event_distribution": dict(event_types),
                "significance": 0.6
            })

        return patterns

    def get_statistics(self):
        """Get graph statistics."""
        if self.graph.number_of_nodes() == 0:
            return {
                "nodes": 0, "edges": 0, "density": 0,
                "components": 0, "entity_types": {},
                "relation_types": {}
            }

        entity_types = defaultdict(int)
        for n in self.graph.nodes:
            et = self.graph.nodes[n].get("type", "unknown")
            entity_types[et] += 1

        relation_types = defaultdict(int)
        for u, v in self.graph.edges:
            rt = self.graph.edges[u, v].get("relation", "unknown")
            relation_types[rt] += 1

        return {
            "nodes": self.graph.number_of_nodes(),
            "edges": self.graph.number_of_edges(),
            "density": round(nx.density(self.graph), 4),
            "components": nx.number_weakly_connected_components(self.graph),
            "entity_types": dict(entity_types),
            "relation_types": dict(relation_types),
            "active_entities": sum(1 for n in self.graph.nodes
                                   if self.graph.nodes[n].get("status") == "active"),
            "anomaly_count": sum(1 for n in self.graph.nodes
                                if self.graph.nodes[n].get("is_anomaly")),
            "recent_events": len([n for n in self.graph.nodes
                                 if self.graph.nodes[n].get("type") == "event"])
        }

    def get_graph_data_for_visualization(self):
        """Get graph data in a format suitable for visualization."""
        nodes = []
        edges = []

        for node_id in self.graph.nodes:
            data = self.graph.nodes[node_id]
            nodes.append({
                "id": node_id,
                "type": data.get("type", "unknown"),
                "label": data.get("class_name",
                                  data.get("event_type", node_id)),
                "status": data.get("status", "active"),
                "is_anomaly": data.get("is_anomaly", False),
                "confidence": data.get("confidence", 0),
                "center": data.get("center", [0, 0])
            })

        for u, v in self.graph.edges:
            data = self.graph.edges[u, v]
            edges.append({
                "source": u,
                "target": v,
                "relation": data.get("relation", "unknown"),
                "weight": data.get("weight", 1.0)
            })

        return {"nodes": nodes, "edges": edges}

    def _map_detection_to_entity(self, class_name):
        """Map detection class to entity type."""
        mapping = {
            "car": "vehicle", "truck": "vehicle",
            "aircraft": "aircraft_obj", "ship": "vessel",
            "residential_building": "building",
            "commercial_building": "building",
            "industrial_facility": "facility",
            "road_segment": "infrastructure",
            "bridge": "infrastructure",
            "power_plant": "facility",
            "port_crane": "infrastructure",
            "military_installation": "facility"
        }
        return mapping.get(class_name, "building")

    def _prune_graph(self, keep_ratio=0.7):
        """Prune old/low-priority nodes."""
        nodes_to_remove = []
        n_to_remove = int(self.graph.number_of_nodes() * (1 - keep_ratio))

        # Remove oldest disappeared entities first
        disappeared = [n for n in self.graph.nodes
                      if self.graph.nodes[n].get("status") == "disappeared"]
        nodes_to_remove.extend(disappeared[:n_to_remove])

        if len(nodes_to_remove) < n_to_remove:
            # Then low-confidence detections
            remaining = n_to_remove - len(nodes_to_remove)
            low_conf = sorted(
                [n for n in self.graph.nodes if n not in nodes_to_remove],
                key=lambda n: self.graph.nodes[n].get("confidence", 0)
            )
            nodes_to_remove.extend(low_conf[:remaining])

        self.graph.remove_nodes_from(nodes_to_remove)

    def _prune_edges(self):
        """Prune excess edges."""
        edges = list(self.graph.edges)
        n_remove = len(edges) - int(GRAPH_MAX_EDGES * 0.7)
        if n_remove > 0:
            self.graph.remove_edges_from(edges[:n_remove])

    def save(self, path=None):
        """Save graph to file."""
        save_path = path or KNOWLEDGE_BASE_DIR / "knowledge_graph.json"
        data = {
            "nodes": [{
                "id": n,
                **{k: v for k, v in self.graph.nodes[n].items()
                   if not isinstance(v, np.ndarray)}
            } for n in self.graph.nodes],
            "edges": [{
                "source": u, "target": v,
                **{k: v for k, v in self.graph.edges[u, v].items()
                   if not isinstance(v, np.ndarray)}
            } for u, v in self.graph.edges],
            "stats": self.get_statistics(),
            "saved_at": datetime.now().isoformat()
        }

        with open(save_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)

    def load(self, path=None):
        """Load graph from file."""
        load_path = path or KNOWLEDGE_BASE_DIR / "knowledge_graph.json"
        if not load_path.exists():
            return False

        with open(load_path) as f:
            data = json.load(f)

        self.graph.clear()
        for node in data.get("nodes", []):
            node_id = node.pop("id")
            self.graph.add_node(node_id, **node)

        for edge in data.get("edges", []):
            src = edge.pop("source")
            tgt = edge.pop("target")
            self.graph.add_edge(src, tgt, **edge)

        return True
