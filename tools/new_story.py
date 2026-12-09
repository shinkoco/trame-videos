import json,sys,pathlib
ROOT=pathlib.Path(__file__).resolve().parent.parent
def save(slug,title,accent,scenes,sources,caption,hashtags,yt_title,prompts,theme):
    d=ROOT/f"histoires/{slug}"; (d/"images").mkdir(parents=True,exist_ok=True)
    sc=[{"spoken":s,"display":ds,"stats":st} for (s,ds,st) in scenes]
    json.dump({"slug":slug,"title":title,"accent":accent,"recolor_orange_to_red":False,"scenes":sc,"sources":sources,
      "caption":caption,"hashtags":hashtags,"yt_title":yt_title,"status":"images-a-faire",
      "midjourney":{"theme":theme,"prompts":prompts}},open(d/"script.json","w"),ensure_ascii=False,indent=1)
    words=sum(len(s["spoken"].split()) for s in sc)
    print(slug,len(sc),"scènes",words,"mots ≈",round(words/2.75),"s de voix")
