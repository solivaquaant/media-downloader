import os
import shutil
import uuid
from typing import Optional
from fastapi import FastAPI, BackgroundTasks, HTTPException, Request, File, UploadFile, Form
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import yt_dlp

app = FastAPI(title="Media downloader")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

TEMP_DIR = "temp"
os.makedirs(TEMP_DIR, exist_ok=True)

# Helper functions
def cleanup_file(path: str):
    """Delete temporary file after download completes."""
    try:
        if path and os.path.exists(path):
            os.remove(path)
            print(f"Deleted temp file: {path}")
    except Exception as e:
        print(f"Error deleting file {path}: {e}")

def parse_time_to_seconds(time_str: str) -> float:
    """Convert HH:MM:SS to total seconds manually."""
    if not time_str:
        return 0.0
    try:
        parts = list(map(float, time_str.split(':')))
        seconds = 0
        for part in parts:
            seconds = seconds * 60 + part
        return seconds
    except ValueError:
        return 0.0

def get_ydl_opts(format_type: str, start_time: str, end_time: str, output_path: str, cookie_path: str = None):
    """Configure yt-dlp options."""
    opts = {
        'outtmpl': output_path,
        'quiet': True,
        'no_warnings': True,
        'nocheckcertificate': True,
        
        # Simulate Chrome User Agent on Windows
        'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        
        # Add referer to trick server
        'referer': 'https://www.google.com/',
        
        # Format selection
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best' if format_type == 'mp4' else 'bestaudio/best',
    }
    
    # Configure MP3 conversion
    if format_type == 'mp3':
        opts['postprocessors'] = [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }]
    
    # Configure video trimming
    if start_time or end_time:
        start_sec = parse_time_to_seconds(start_time)
        end_sec = parse_time_to_seconds(end_time) if end_time else None
        
        opts['download_ranges'] = yt_dlp.utils.download_range_func(
            None, 
            [(start_sec, end_sec if end_sec else float('inf'))]
        )
        opts['force_keyframes_at_cuts'] = True

    # Configure cookies
    if cookie_path:
        opts['cookiefile'] = cookie_path

    return opts

# API endpoints
# 1. Root endpoint serving the main HTML page
@app.get("/")
async def read_root():
    return FileResponse('static/index.html')

# 2. Video download endpoint
@app.post("/download")
async def download_video(
    background_tasks: BackgroundTasks,
    url: str = Form(...),
    format: str = Form("mp4"),
    start_time: Optional[str] = Form(None),
    end_time: Optional[str] = Form(None),
    cookies_file: Optional[UploadFile] = File(None)
):
    cookie_temp_path = None
    final_filepath = ""

    try:
        # Create unique ID for this request
        file_id = str(uuid.uuid4())
        base_filename = os.path.join(TEMP_DIR, file_id)
        
        # 1. Save temporary cookie file (if provided)
        if cookies_file:
            cookie_temp_path = f"{base_filename}_cookies.txt"
            with open(cookie_temp_path, "wb") as buffer:
                shutil.copyfileobj(cookies_file.file, buffer)

        # 2. Get configuration options
        ydl_opts = get_ydl_opts(format, start_time, end_time, f"{base_filename}.%(ext)s", cookie_temp_path)

        # 3. Download
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            
            # Determine actual file extension
            if format == 'mp3':
                downloaded_ext = "mp3"
            else:
                downloaded_ext = info.get('ext', 'mp4')
            
            final_filepath = f"{base_filename}.{downloaded_ext}"
            
            # Get video title for returned filename
            title = info.get('title', 'video_download')
            safe_title = "".join([c for c in title if c.isalnum() or c in (' ', '-', '_')]).strip()            
            from urllib.parse import quote
            encoded_title = quote(title)

        # 4. Check if file exists
        if not os.path.exists(final_filepath):
            raise HTTPException(status_code=500, detail="File processing failed or not found.")

        # 5. Schedule file cleanup after response completes
        background_tasks.add_task(cleanup_file, final_filepath)
        if cookie_temp_path:
             background_tasks.add_task(cleanup_file, cookie_temp_path)

        # 6. Return file
        return FileResponse(
            path=final_filepath,
            headers={
                "Content-Disposition": f"attachment; filename*=utf-8''{encoded_title}.{downloaded_ext}"
            },
            media_type="application/octet-stream",
        )

    except Exception as e:
        if cookie_temp_path: cleanup_file(cookie_temp_path)
        if final_filepath: cleanup_file(final_filepath)
        print(f"Download Error: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Error: {str(e)}")