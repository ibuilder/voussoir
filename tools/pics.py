"""Perspective pictures for the cover, the build sheet and the page."""
import sys; sys.path.insert(0, "tools"); from shot import shots
V = "__v.fly([41,31,40],[0,17,0],true)"
shots([("docs/cover.jpg", 1400, 1606, "__v.set({mode:'whole'});__v.fly([-112,30,74],[-20,33,0],true)"), ("docs/img-nave.jpg", 1600, 1000, "__v.view('nave',true)"), ("docs/img-lantern.jpg", 1200, 1000, "__v.view('up',true)"), ("docs/grounds.jpg", 1600, 1000, "__v.set({mode:'whole'});__v.fly([-185,105,225],[-22,20,22],true)"), ("docs/systems.jpg", 1500, 1000, "__v.set({mode:'systems'});__v.fly([-88,36,-98],[-10,11,0],true)")])
shots([(f"docs/views/bay{p}.jpg", 1200, 896, f"__v.setp({p});"+V) for p in (0, 2, 5, 8, 11, 13)], "bay-model.json")
