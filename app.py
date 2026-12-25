from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yt_dlp

app = FastAPI(title="OmniSave Multi-Platform Downloader API")

# Allow frontend from any domain (Cloudflare Pages / localhost)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class VideoRequest(BaseModel):
    url: str

@app.get("/")
def home():
    return {"status": "online", "message": "OmniSave yt-dlp API is running"}

@app.post("/api/extract")
def extract_video(req: VideoRequest):
    url = req.url.strip()
    if not url.startswith("http"):
        raise HTTPException(status_code=400, detail="Please enter a valid URL starting with http/https")

   from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yt_dlp
import os

app = FastAPI(title="OmniSave Multi-Platform Downloader API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class VideoRequest(BaseModel):
    url: str

@app.get("/")
def home():
    return {"status": "online", "message": "OmniSave yt-dlp API is running"}

@app.post("/api/extract")
def extract_video(req: VideoRequest):
    url = req.url.strip()
    if not url.startswith("http"):
        raise HTTPException(status_code=400, detail="Please enter a valid URL starting with http/https")

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "extract_flat": False,
        # Bypass YouTube bot check using mobile/tv player clients
        "extractor_args": {
            "youtube": {
                "player_client": ["android", "ios", "tv_embedded"]
            }
        },
        "http_headers": {
            "User-Agent": "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36"
        }
    }

    # Agar Render par cookies.txt upload ki hai to use bhi use karega
    if os.path.exists("cookies.txt"):
        ydl_opts["cookiefile"] = "cookies.txt"

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

        formats_list = []
        seen = set()

        for f in info.get("formats", []):
            vcodec = f.get("vcodec", "none")
            acodec = f.get("acodec", "none")
            ext = f.get("ext", "")
            dl_url = f.get("url")

            if not dl_url or ext not in ["mp4", "m4a", "webm"]:
                continue

            if vcodec != "none" and acodec != "none":
                height = f.get("height") or 0
                label = f"{height}p ({ext.upper()})" if height else f"Standard ({ext.upper()})"
                if label not in seen:
                    seen.add(label)
                    formats_list.append({
                        "quality": label,
                        "ext": ext,
                        "type": "video",
                        "filesize": f.get("filesize") or f.get("filesize_approx"),
                        "url": dl_url
                    })
            elif vcodec == "none" and acodec != "none" and ext == "m4a":
                abr = round(f.get("abr") or 128)
                label = f"Audio {abr}kbps (M4A)"
                if label not in seen:
                    seen.add(label)
                    formats_list.append({
                        "quality": label,
                        "ext": "m4a",
                        "type": "audio",
                        "filesize": f.get("filesize") or f.get("filesize_approx"),
                        "url": dl_url
                    })

        if not formats_list and info.get("url"):
            formats_list.append({
                "quality": "Best Quality (MP4)",
                "ext": info.get("ext", "mp4"),
                "type": "video",
                "filesize": info.get("filesize"),
                "url": info.get("url")
            })

        return {
            "title": info.get("title", "Downloaded Media"),
            "thumbnail": info.get("thumbnail", ""),
            "platform": info.get("extractor_key", "Web"),
            "duration": info.get("duration_string", ""),
            "formats": formats_list[:8]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not fetch video: {str(e)[:180]}")
