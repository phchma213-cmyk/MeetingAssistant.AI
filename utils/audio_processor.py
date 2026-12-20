
# Goal:- correct audio format me lana hai aur chunking karna hai.

import yt_dlp
from pydub import AudioSegment
import os
import static_ffmpeg
import shutil

# Add FFmpeg and FFprobe to PATH
static_ffmpeg.add_paths()

# Verify both executables
# print("FFmpeg:", shutil.which("ffmpeg"))
# print("FFprobe:", shutil.which("ffprobe"))

DOWNLOAD_DIR = "downloads" # this folder stores downloaded audio files.
os.makedirs(DOWNLOAD_DIR,exist_ok=True) # creates the downloads directory.

# this is usable code extracted from yt_dlp repo using claude_code
# this function helps to converts video in audio  format using url.
def download_youtube_audio(url :str) ->str:
    output_path = os.path.join(DOWNLOAD_DIR, "%(title)s.%(ext)s") # output_path-> jaha save karna chahte hai.
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_path,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
                "preferredquality": "192",
            }
        ],
        "quiet": True, # to see the download progress.
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True) # extract information from file
        filename = ydl.prepare_filename(info).replace(".webm", ".wav").replace(".m4a", ".wav") # convert to .wav format.
    return filename   


# converted all type of audio files to .wav file to a fixed format that wisper.AI allows.
def convert_to_wav(input_path: str) -> str:
    """Convert any audio/video file to WAV format using pydub."""
    output_path = os.path.splitext(input_path)[0] + "_converted.wav" # split path in title and extention then add _converted.wav to title.
    audio = AudioSegment.from_file(input_path)                # decides which type of file is this(ex:-mp3,mp4,wav...)
    audio = audio.set_channels(1).set_frame_rate(16000) #16khz -> wishper sweetspot # set_channels(1)-> means ek bar me hi aawaz aayega dono headphone me.
    audio.export(output_path, format="wav") # now save output_path in clean .wav format
    return output_path


# convert audio into chunks(default 10 min) bcz wishper.ai cannot process long video at once.
def chunk_audio(wav_path : str , chunk_minutes : int = 10) -> list: 
    audio = AudioSegment.from_wav(wav_path)  # loading the audio.
    chunk_ms = chunk_minutes * 60 * 1000  # as chunking process works in miliseconds so convert chunks into miliseconds.

    chunks = []  

    for i, start in enumerate(range(0,len(audio),chunk_ms)): # (start,end,steps) i->0->6000000(1ms step at a time.)
        chunk = audio[start : start + chunk_ms]   # creating the chunk of long audio.
        chunk_path = f"{wav_path}_chunk_{i}.wav"  # creating the chunkPath
        chunk.export(chunk_path , format = "wav") # saving the chunk_path in .wav format

        chunks.append(chunk_path)
    
    return chunks


# for user Usecase -> using all the above functions one after another. 
def process_input(source: str) -> list:
    if source.startswith("http://") or source.startswith("https://"):
        print("Detected YouTube URL. Downloading audio...")
        wav_path = download_youtube_audio(source)
    else:
        print("Detected local file. Converting to WAV...")
        wav_path = convert_to_wav(source)

    print("Chunking audio...")
    chunks = chunk_audio(wav_path)
    print(f"Audio ready — {len(chunks)} chunk(s) created.")
    return chunks


