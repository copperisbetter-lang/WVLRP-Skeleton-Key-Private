#!/usr/bin/env python3
"""Exact GLB binary; numerical distance sampling only, NOT visual clothing fit approval."""
import json
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from inspect_bikini_compatibility import load, BASE_SHA, DONOR_SHA

def read_accessor(g, idx):
    doc,b=g["doc"],g["binary"];a=doc["accessors"][idx];v=doc["bufferViews"][a["bufferView"]]
    n=a["count"];component=a["componentType"];kind=a["type"]
    typ={5121:"u1",5123:"<u2",5125:"<u4",5126:"<f4"}[component]
    width={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}[kind]
    dt=np.dtype(typ);start=v.get("byteOffset",0)+a.get("byteOffset",0)
    stride=v.get("byteStride",dt.itemsize*width)
    return np.ndarray((n,width), dtype=dt, buffer=b, offset=start, strides=(stride,dt.itemsize)).copy()

def surface_vertices(g, predicate):
    doc=g["doc"];m=doc["meshes"][0]
    names=[x.get("name","") for x in doc.get("materials",[])]
    points=read_accessor(g,m["primitives"][0]["attributes"]["POSITION"]).astype(float)
    selected=set()
    included=[]
    for pi,p in enumerate(m["primitives"]):
        material=names[p.get("material",0)]
        if predicate(material):
            included.append({"primitive":pi,"material":material})
            ids=read_accessor(g,p["indices"]).reshape(-1)
            selected.update(map(int,np.unique(ids)))
    arr=points[np.fromiter(selected,dtype=np.int64)] if selected else np.empty((0,3))
    return arr,included

def quantile_report(distances):
    if len(distances)==0:return {}
    return { "count":int(len(distances)), "mean_m":float(np.mean(distances)),
             "median_m":float(np.median(distances)), "p95_m":float(np.quantile(distances,.95)),
             "max_m":float(np.max(distances)) }

def bounded_sample(a, limit=4000):
    if len(a)<=limit:return a
    return a[np.linspace(0,len(a)-1,limit,dtype=int)]

def compare(src,donor):
    host,host_parts=surface_vertices(src,lambda name:name in ("Skin","Skin details"))
    donor_body,donor_parts=surface_vertices(donor,lambda name:name in ("Skin","Skin details"))
    cloth,cloth_parts=surface_vertices(donor,lambda name:"bikini" in name.lower())
    if not len(host) or not len(donor_body) or not len(cloth):raise RuntimeError("Actual body or garment surfaces not found")
    tree_host=cKDTree(host);tree_donor=cKDTree(donor_body)
    donor_to_host=tree_host.query(bounded_sample(donor_body),k=1)[0]
    host_to_donor=tree_donor.query(bounded_sample(host),k=1)[0]
    garment_to_host=tree_host.query(bounded_sample(cloth),k=1)[0]
    scale=float((host.max(axis=0)[1]-host.min(axis=0)[1])/(donor_body.max(axis=0)[1]-donor_body.min(axis=0)[1]))
    scaled_donor=donor_body*scale
    scaled_cloth=cloth*scale
    host_tree=cKDTree(host)
    donor_scaled_tree=cKDTree(scaled_donor)
    donor_to_host_scaled=host_tree.query(bounded_sample(scaled_donor),k=1)[0]
    host_to_donor_scaled=donor_scaled_tree.query(bounded_sample(host),k=1)[0]
    garment_to_host_scaled=host_tree.query(bounded_sample(scaled_cloth),k=1)[0]
    return {"source":"Genuine Gina5 and Gina6 GLB bytes verified by sha256 in private runner",
      "host_body_vertices_used":len(host),"donor_body_vertices_used":len(donor_body),"donor_clothing_vertices_used":len(cloth),
      "host_body_bounds_m":[host.min(axis=0).tolist(),host.max(axis=0).tolist()],
      "donor_body_bounds_m":[donor_body.min(axis=0).tolist(),donor_body.max(axis=0).tolist()],
      "garment_bounds_m":[cloth.min(axis=0).tolist(),cloth.max(axis=0).tolist()],
      "donor_body_to_gina5_body_closest_vertex_distances":quantile_report(donor_to_host),
      "gina5_body_to_donor_body_closest_vertex_distances":quantile_report(host_to_donor),
      "garment_to_gina5_body_closest_vertex_distances":quantile_report(garment_to_host),
      "donor_to_gina5_uniform_scale_by_height":scale,
      "scaled_donor_body_to_gina5_body_closest_distances":quantile_report(donor_to_host_scaled),
      "scaled_gina5_body_to_donor_body_closest_distances":quantile_report(host_to_donor_scaled),
      "scaled_garment_to_gina5_body_closest_distances":quantile_report(garment_to_host_scaled),
      "host_body_primitives":host_parts,"donor_body_primitives":donor_parts,"garment_primitives":cloth_parts,
      "limitations":["Nearest-vertex distances cannot prove surface normal clearance or clothing fit",
        "These are undeformed bind pose positions, not standing/sitting/motion collision results",
        "No mesh was modified; source gold donor belongs to Gina6, not Gina5",
        "If body-to-body distances are large, rigid transplant or naïve shared-index reattachment is unsafe"]}

if __name__=="__main__":
    base=load(sys.argv[1],BASE_SHA);donor=load(sys.argv[2],DONOR_SHA)
    out=compare(base,donor);p=Path(sys.argv[3]);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(out,indent=2)+"\n")
    print("Body-to-body nearest",out["donor_body_to_gina5_body_closest_vertex_distances"])
    print("Garment-to-host nearest",out["garment_to_gina5_body_closest_vertex_distances"])
