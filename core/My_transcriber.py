
# Goal:- goal of this python file is that generate the transcription of the video/audio.

import whisper
import os
from dotenv import load_dotenv
load_dotenv()
import torch

WHISPER_MODEL = os.getenv("WHISPER_MODEL","small")

_model =None



# loading the model locally to the PC
def load_model():
    global _model

    if _model ==None:
        device="cuda" if torch.cuda.is_available() else "cpu"
        print(f"loading model ...")
        _model= whisper.load_model(WHISPER_MODEL,device=device)
        print("whisper model loaded successfully")

    return _model

# transcribing 1 chunk using model.
def transcribe_chunk(chunk_path: str,translate:bool=True) -> str:

    model = load_model()  

    task= "translate" if translate else "transcribe"
    result = model.transcribe(chunk_path, task=task,fp16=torch.cuda.is_available())  
    return result["text"] 

def transcribe_all(chunks : list,translate :bool=True)->str:
    full_transcript=""

    for i , chunk in enumerate(chunks):
        print(f"Transcribing chunk {i+1}")
        text=transcribe_chunk(chunk,translate=translate)

        full_transcript+=text + " "

        print("Transcription completed")
        return full_transcript


