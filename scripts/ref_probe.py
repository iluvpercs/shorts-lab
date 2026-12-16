import json, urllib.request, pathlib

key = [l.split("=", 1)[1].strip() for l in open(".env") if l.startswith("YOUTUBE_API_KEY")][0]
vid = "7kMrLlXsQUU"

def get(url):
    return json.load(urllib.request.urlopen(url))

d = get(f"https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails&id={vid}&key={key}")["items"][0]
s = d["snippet"]
cid = s["channelId"]
print(json.dumps({
    "title": s["title"], "channel": s["channelTitle"], "channelId": cid,
    "desc": s["description"][:400], "tags": s.get("tags", [])[:20],
    "views": d["statistics"].get("viewCount"), "likes": d["statistics"].get("likeCount"),
    "comments": d["statistics"].get("commentCount"), "dur": d["contentDetails"]["duration"],
    "published": s["publishedAt"],
}, ensure_ascii=False, indent=1))

th = s["thumbnails"]
url = (th.get("maxres") or th.get("high") or th.get("medium"))["url"]
pathlib.Path("data/ref.jpg").write_bytes(urllib.request.urlopen(url).read())

ch = get(f"https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics,contentDetails&id={cid}&key={key}")["items"][0]
print("CHANNEL", ch["snippet"]["title"], ch["statistics"].get("subscriberCount"), ch["statistics"].get("videoCount"))

# latest 10 uploads of the channel
pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]
items = get(f"https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&playlistId={pl}&maxResults=10&key={key}")["items"]
ids = ",".join(i["contentDetails"]["videoId"] for i in items)
vids = get(f"https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics&id={ids}&key={key}")["items"]
for v in vids:
    print(v["statistics"].get("viewCount"), "|", v["snippet"]["title"][:80])
