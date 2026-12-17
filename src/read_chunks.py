from kokoro import KPipeline
from IPython.display import display, Audio
import soundfile as sf
import torch
import os
import numpy as np
from chapters_to_chunks import Chunk
import subprocess

SR = 24000
pipeline_en = KPipeline(lang_code='a')
pipeline_fr = KPipeline(lang_code='f')

def speak(pipeline, text, voice):
    chunks = [audio.numpy() for _, _, audio in pipeline(text, voice=voice)]
    return np.concatenate(chunks) if chunks else np.zeros(0, dtype=np.float32)

def process_line(line):
    return Chunk.from_data_string(line)

def compress_file(filepath):
    subprocess.Popen(["src/compress-file.sh", filepath], stdout=subprocess.DEVNULL)

chapter_chunks_dir = "src/chapters_chunked/"

chapter_audio_dir = "src/audio/chunks/"

books_filenames = os.listdir(chapter_chunks_dir)

chapter_filenames = os.listdir(chapter_chunks_dir)
# chapter_filenames = [chapter_filenames[0]]

for book_name in books_filenames:
    filepath = f"{chapter_chunks_dir}{book_name}/"


    chapter_filenames = os.listdir(filepath)

    for filename in chapter_filenames:
        print("Starting "+filename+"...")

        with open(filepath+filename, 'r') as file:
            chunks = [process_line(l) for l in file if len(l) > 1]
        
        for i in range(len(chunks)):
            chunk = chunks[i]
            speech_en = speak(pipeline_en, chunk.text_en, 'af_heart')
            print(f"\r{filename} English TTS {i}\t French TTS {i-1}   ", end="", flush=True)
            speech_fr = speak(pipeline_fr, chunk.text_fr, 'ff_siwis')
            print(f"\r{filename} English TTS {i}\t French TTS {i}   ", end="", flush=True)

            base_audio_filename = "{}_{}_{}".format(chunk.chapter, chunk.verse, chunk.chunk_num)

            write_dir = chapter_audio_dir+book_name+"/"
            os.makedirs(write_dir, exist_ok=True)
            audio_filename_en = write_dir+base_audio_filename+"_en.wav"
            audio_filename_fr = write_dir+base_audio_filename+"_fr.wav"

            sf.write(audio_filename_en, speech_en, SR)
            sf.write(audio_filename_fr, speech_fr, SR)

            compress_file(audio_filename_en)
            compress_file(audio_filename_fr)