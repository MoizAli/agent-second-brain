#!/usr/bin/env python3
"""
brain_graph.py - generate an Obsidian-style interactive knowledge graph of Second Brain.

Scans active .md files (archive/, _archive/, _inbox/, .git excluded), builds:
  - nodes: one per file, sized by CONNECTION COUNT (degree), colored by folder
  - edges: explicit markdown links + "mention" edges (file A talks about file B)

Layout design (v2):
  - connected nodes are pulled toward their folder's cluster centroid
  - orphan nodes (zero connections) sit in an outer ring, Obsidian-style,
    instead of being flung to the corners by the charge force
  - auto zoom-to-fit when the simulation settles
  - labels appear for hubs by default and for everything when zoomed in

Outputs a single self-contained brain-graph.html.
Usage: python3 brain_graph.py [--brain PATH] [--out FILE]
"""
import argparse
import json
import math
import re
from pathlib import Path

EXCLUDE_DIRS = {"archive", "_archive", "_inbox", ".git", ".obsidian"}
STOP_STEMS = {"readme", "index", "log", "notes", "contacts", "decisions", "goals",
              "ideas", "meetings", "projects", "routines", "skills", "tools",
              "visa", "templates", "state", "action-items", "_index", "license"}

LINK_RE = re.compile(r"\]\(([^)#\s]+\.md)\)")


def collect_files(brain: Path):
    files = []
    for p in brain.rglob("*.md"):
        rel = p.relative_to(brain)
        if any(part in EXCLUDE_DIRS for part in rel.parts):
            continue
        files.append(rel)
    return sorted(files)


def group_of(rel: Path):
    return rel.parts[0] if len(rel.parts) > 1 else "root"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--brain", default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    brain = Path(args.brain) if args.brain else Path(__file__).resolve().parent.parent
    out = Path(args.out) if args.out else brain / "brain-graph.html"

    rels = collect_files(brain)
    idx = {str(r): i for i, r in enumerate(rels)}
    texts = {}
    nodes = []
    for r in rels:
        p = brain / r
        try:
            t = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            t = ""
        texts[str(r)] = t.lower()
        nodes.append({"id": str(r), "label": r.stem, "group": group_of(r),
                      "lines": t.count("\n") + 1})

    keys = {}
    for r in rels:
        stem = r.stem.lower()
        if stem in STOP_STEMS or len(stem) < 6:
            continue
        keys[str(r)] = [stem, stem.replace("-", " "), stem.replace("_", " ")]

    edges = {}

    def add_edge(a, b, w, kind):
        if a == b:
            return
        k = (min(a, b), max(a, b))
        if k not in edges:
            edges[k] = {"w": 0, "kind": kind}
        edges[k]["w"] += w
        if kind == "link":
            edges[k]["kind"] = "link"

    for src, text in texts.items():
        base = Path(src).parent
        for target in LINK_RE.findall(text):
            cand = str((base / target).resolve().relative_to(brain.resolve())) \
                if (brain / base / target).exists() else target.lstrip("./")
            if cand in idx:
                add_edge(src, cand, 3, "link")
        for tgt, variants in keys.items():
            if tgt == src:
                continue
            c = sum(text.count(v) for v in set(variants))
            if c >= 2:
                add_edge(src, tgt, min(c, 10), "mention")

    links = [{"source": a, "target": b, "w": e["w"], "kind": e["kind"]}
             for (a, b), e in edges.items()]

    # degree-based size
    deg = {n["id"]: 0 for n in nodes}
    for l in links:
        deg[l["source"]] += 1
        deg[l["target"]] += 1
    for n in nodes:
        d = deg[n["id"]]
        n["deg"] = d
        n["size"] = 3.5 + math.sqrt(d) * 2.4 if d else 3.0

    groups = sorted({n["group"] for n in nodes})
    palette = ["#7aa2f7", "#9ece6a", "#e0af68", "#f7768e", "#bb9af7", "#7dcfff",
               "#ff9e64", "#73daca", "#c0caf5", "#db4b4b", "#41a6b5", "#ffc777"]
    colors = {g: palette[i % len(palette)] for i, g in enumerate(groups)}

    data = json.dumps({"nodes": nodes, "links": links, "colors": colors})

    html = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Second Brain Graph</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.8.5/d3.min.js"></script>
<style>
 body{margin:0;background:#16161e;color:#c0caf5;font:13px -apple-system,Segoe UI,sans-serif;overflow:hidden}
 #top{position:fixed;top:10px;left:10px;z-index:10;background:#1a1b26d9;padding:10px 14px;border-radius:10px;max-width:280px}
 #top h1{font-size:14px;margin:0 0 6px}
 #search{width:100%;box-sizing:border-box;background:#24283b;border:1px solid #3b4261;color:#c0caf5;border-radius:6px;padding:5px 8px;outline:none}
 #legend{margin-top:8px;line-height:1.7}
 .lg{display:inline-block;margin-right:10px;white-space:nowrap;cursor:pointer}
 .dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:4px;vertical-align:-1px}
 #info{position:fixed;bottom:10px;left:10px;z-index:10;background:#1a1b26d9;padding:8px 12px;border-radius:10px;max-width:420px;display:none}
 text{fill:#9aa5ce;pointer-events:none;text-shadow:0 1px 3px #16161e,0 0 4px #16161e}
 #stats{color:#565f89;margin-top:6px;font-size:11px}
</style></head><body>
<div id="top"><h1>Second Brain knowledge graph</h1>
<input id="search" placeholder="search files..."/>
<div id="legend"></div><div id="stats"></div></div>
<div id="info"></div>
<svg id="g" width="100%" height="100%"></svg>
<script>
const DATA = __DATA__;
const W=innerWidth,H=innerHeight,CX=W/2,CY=H/2;
const svg=d3.select('#g').attr('viewBox',[0,0,W,H]);
const root=svg.append('g');

// --- cluster centroids: connected groups arranged on an inner circle ---
const groups=[...new Set(DATA.nodes.map(n=>n.group))];
const conn=groups.filter(g=>DATA.nodes.some(n=>n.group===g&&n.deg>0));
const centroid={};
conn.forEach((g,i)=>{const a=2*Math.PI*i/conn.length;
 centroid[g]=[CX+Math.cos(a)*Math.min(W,H)*0.16,CY+Math.sin(a)*Math.min(W,H)*0.16];});
// orphans: park on an outer ring, Obsidian-style
const orph=DATA.nodes.filter(n=>n.deg===0);
orph.forEach((n,i)=>{const a=2*Math.PI*i/Math.max(orph.length,1);
 n.ox=CX+Math.cos(a)*Math.min(W,H)*0.42;n.oy=CY+Math.sin(a)*Math.min(W,H)*0.42;});

const link=root.append('g').selectAll('line').data(DATA.links).join('line')
 .attr('stroke',d=>d.kind==='link'?'#7aa2f7':'#414868')
 .attr('stroke-opacity',0.5).attr('stroke-width',d=>Math.min(0.4+d.w*0.15,2.2));
const node=root.append('g').selectAll('circle').data(DATA.nodes).join('circle')
 .attr('r',d=>d.size).attr('fill',d=>DATA.colors[d.group])
 .attr('fill-opacity',d=>d.deg?0.95:0.45)
 .attr('stroke','#16161e').attr('stroke-width',1).style('cursor','pointer');
const label=root.append('g').selectAll('text').data(DATA.nodes).join('text')
 .text(d=>d.label).attr('font-size',d=>d.deg>=10?11:9).attr('dx',d=>d.size+3).attr('dy',3)
 .attr('opacity',d=>d.deg>=8?1:0);

const adj={};DATA.links.forEach(l=>{(adj[l.source]=adj[l.source]||new Set()).add(l.target);(adj[l.target]=adj[l.target]||new Set()).add(l.source);});
const info=document.getElementById('info');
node.on('click',(e,d)=>{
 const nb=adj[d.id]||new Set();
 node.attr('fill-opacity',n=>n.id===d.id||nb.has(n.id)?1:0.08);
 link.attr('stroke-opacity',l=>(l.source.id===d.id||l.target.id===d.id)?0.95:0.04);
 label.attr('opacity',n=>n.id===d.id||nb.has(n.id)?1:0);
 info.style.display='block';
 info.innerHTML='<b>'+d.id+'</b><br>'+d.lines+' lines &middot; '+nb.size+' connections';
});
let zoomK=1;
function resetView(){node.attr('fill-opacity',d=>d.deg?0.95:0.45);link.attr('stroke-opacity',0.5);
 label.attr('opacity',d=>zoomK>1.6?1:(d.deg>=8?1:0));info.style.display='none';}
node.on('mouseover',(e,d)=>label.filter(n=>n.id===d.id).attr('opacity',1))
    .on('mouseout',()=>{if(info.style.display==='none')label.attr('opacity',d=>zoomK>1.6?1:(d.deg>=8?1:0));});
node.append('title').text(d=>d.id);

const sim=d3.forceSimulation(DATA.nodes)
 .force('link',d3.forceLink(DATA.links).id(d=>d.id)
   .distance(d=>50-Math.min(d.w*2,28)).strength(d=>Math.min(0.15+d.w*0.04,0.8)))
 .force('charge',d3.forceManyBody().strength(d=>d.deg?-70:-8).distanceMax(380))
 .force('x',d3.forceX(d=>d.deg?centroid[d.group][0]:d.ox).strength(d=>d.deg?0.07:0.4))
 .force('y',d3.forceY(d=>d.deg?centroid[d.group][1]:d.oy).strength(d=>d.deg?0.07:0.4))
 .force('collide',d3.forceCollide().radius(d=>d.size+3));
sim.on('tick',()=>{
 link.attr('x1',d=>d.source.x).attr('y1',d=>d.source.y).attr('x2',d=>d.target.x).attr('y2',d=>d.target.y);
 node.attr('cx',d=>d.x).attr('cy',d=>d.y);
 label.attr('x',d=>d.x).attr('y',d=>d.y);
});
// auto zoom-to-fit once settled
const zoom=d3.zoom().scaleExtent([0.15,6]).on('zoom',e=>{root.attr('transform',e.transform);
 zoomK=e.transform.k;if(info.style.display==='none')label.attr('opacity',d=>zoomK>1.6?1:(d.deg>=8?1:0));});
svg.call(zoom).on('dblclick.zoom',null).on('dblclick',resetView);
sim.on('end',()=>{
 const xs=DATA.nodes.map(n=>n.x),ys=DATA.nodes.map(n=>n.y);
 const x0=Math.min(...xs)-40,x1=Math.max(...xs)+40,y0=Math.min(...ys)-40,y1=Math.max(...ys)+40;
 const k=Math.min(W/(x1-x0),H/(y1-y0),1.8);
 svg.transition().duration(600).call(zoom.transform,
  d3.zoomIdentity.translate(W/2,H/2).scale(k).translate(-(x0+x1)/2,-(y0+y1)/2));
});
node.call(d3.drag()
 .on('start',(e,d)=>{if(!e.active)sim.alphaTarget(0.25).restart();d.fx=d.x;d.fy=d.y;})
 .on('drag',(e,d)=>{d.fx=e.x;d.fy=e.y;})
 .on('end',(e,d)=>{if(!e.active)sim.alphaTarget(0);d.fx=null;d.fy=null;}));
document.getElementById('search').addEventListener('input',e=>{
 const q=e.target.value.toLowerCase();
 node.attr('fill-opacity',d=>!q||d.id.toLowerCase().includes(q)?1:0.06);
 label.attr('opacity',d=>q&&d.id.toLowerCase().includes(q)?1:(q?0.05:(d.deg>=8?1:0)));
});
const lg=document.getElementById('legend');
Object.entries(DATA.colors).forEach(([g,c])=>{
 const s=document.createElement('span');s.className='lg';
 s.innerHTML='<span class="dot" style="background:'+c+'"></span>'+g;
 s.onclick=()=>{node.attr('fill-opacity',d=>d.group===g?1:0.06);
  label.attr('opacity',d=>d.group===g?1:0);};
 lg.appendChild(s);});
document.getElementById('stats').textContent=DATA.nodes.length+' files, '+DATA.links.length+
 ' connections. Click node = focus. Click legend = folder. Double-click = reset. Zoom in for all labels.';
</script></body></html>"""
    out.write_text(html.replace("__DATA__", data), encoding="utf-8")
    n_orph = sum(1 for n in nodes if n["deg"] == 0)
    print(f"wrote {out} ({len(nodes)} nodes, {len(links)} edges, {n_orph} orphans on outer ring)")


if __name__ == "__main__":
    main()
