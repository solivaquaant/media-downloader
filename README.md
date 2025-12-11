# Media downloader

A complete web application to download videos and audio from various online platforms. This project utilizes `FastAPI` for the backend and a modern, responsive frontend built with `vanilla JavaScript` and `TailwindCSS`. It leverages the `yt-dlp` library for media extraction and ffmpeg for post-processing.

## Features

- **Video and audio extraction:** download content in mp4 (video) or mp3 (audio) formats.
- **Time trimming:** download specific sections of a video by specifying start and end times.
- **Authentication support:** upload netscape-formatted cookie files to access age-restricted or premium content.
- **Modern interface:** a sky blue themed ui with a responsive design.
- **Background processing:** automatic cleanup of temporary files after downloads are completed.

## Prerequisites

Before running the application, ensure you have the following installed:

1.  **Python 3.10** or higher.
2.  **FFmpeg:** this is critical for media conversion and trimming.
    - **Windows:** download [ffmpeg](https://ffmpeg.org/) and add the `bin` folder to your system path.
    - **macOS:** run `brew install ffmpeg`.
    - **Linux:** run `sudo apt install ffmpeg`.

## Installation and setup

1.  **Clone the repository**

```bash
git clone https://github.com/solivaquaant/media-downloader.git
cd media-downloader
```

2.  **Create a virtual environment (optional but recommended)**

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

3.  **Install python dependencies**

```bash
pip install -r requirements.txt
```

## Running the application

1.  **Start the server**: Run the following command in the root directory:

```bash
uvicorn app.main:app --reload
```

2.  **Access the application**: Open your web browser and navigate to:
    `http://127.0.0.1:8000`

## Docker deployment

You can run the application in a containerized environment to avoid manual `ffmpeg` installation.

1.  **Build the image**

```bash
docker build -t media-downloader .
```

2.  **Run the container**

```bash
docker run -p 8000:8000 media-downloader
```

## Api reference

The backend provides a single endpoint for processing downloads.

### POST /download

Accepts `multipart/form-data`.

**Parameters:**

- `url` (string, required): the url of the video to download.
- `format` (string, required): either `mp4` or `mp3`.
- `start_time` (string, optional): start timestamp in `HH:MM:SS` format.
- `end_time` (string, optional): end timestamp in `HH:MM:SS` format.
- `cookies_file` (file, optional): a `.txt` or `.json` file containing netscape formatted cookies.

**Response:**

- Returns the file stream with the correct content-disposition header.

## Project structure

```text
yt-downloader/
├── app/
│   ├── __init__.py
│   ├── main.py          # main application logic
├── static/
│   ├── index.html       # frontend user interface
│   ├── script.js        # frontend logic
│   ├── styles.css       # custom styling
├── temp/                # temporary storage (auto-generated)
├── Dockerfile           # docker configuration
├── requirements.txt     # python dependencies
└── README.md            # project documentation
```
