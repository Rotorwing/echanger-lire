from IPython.display import display, Audio
import os
import subprocess
import re


pronunciations_en = []
pronunciations_fr = []
with open("src/pronunciations", 'r') as file:
        pronunciations_en = [l.strip().split(":") for l in file if len(l) > 1]

def chunk_text(string):
    splits = re.split(r'([;.])', string)
    merged_splits = []
    j = 1
    while j < len(splits):
        if len(splits[j]) == 1 and splits[j] in '.;':
            merged_splits.append(splits[j-1].strip()+splits[j].strip())
            j += 2
        else:
            merged_splits.append(splits[j].strip())
            j += 1
    
    return merged_splits

def find_next_of(string, start, chars):
    for i in range(start, len(string)):
        if string[i] in chars:
            return i
    return -1

class Chunk:
    def __init__(self, chapter=None, verse=None, chunk_num=None, text_en=None, text_fr=None):
        self.chapter = chapter
        self.verse = verse
        self.chunk_num = chunk_num
        self.text_en = text_en
        self.text_fr = text_fr
    
    def split_chunk(self):
        if self.chunk_num: raise ValueError("Cannot divide a chunk with a chunk number")

        cut_chars = ['.', ';']
        min_chunk_size = 15
        
        texts_en = []
        texts_fr = []

        last_cut_en = 0
        start_cut_en = 0
        last_cut_fr = 0
        start_cut_fr = 0

        while True:
            new_cut_en = find_next_of(self.text_en, start_cut_en, cut_chars)
            new_cut_fr = find_next_of(self.text_fr, start_cut_fr, cut_chars)

            if new_cut_en == -1 or new_cut_fr == -1 : 
                break

            if min(new_cut_en-last_cut_en, new_cut_fr-last_cut_fr) < min_chunk_size:
                start_cut_en = new_cut_en+1
                start_cut_fr = new_cut_fr+1
                continue

            texts_en.append(self.text_en[last_cut_en:new_cut_en+1])
            texts_fr.append(self.text_fr[last_cut_fr:new_cut_fr+1])

            start_cut_en = new_cut_en+1
            start_cut_fr = new_cut_fr+1
            last_cut_en = new_cut_en+1
            last_cut_fr = new_cut_fr+1
        
        if last_cut_en+1 < len(self.text_en):
            texts_en.append(self.text_en[last_cut_en:])

        if last_cut_fr+1 < len(self.text_fr):
            texts_fr.append(self.text_fr[last_cut_fr:])
        
        # print(texts_en)
        # print(texts_fr)
        # print('{} != {} or {} < 2:'.format(len(texts_en), len(texts_fr), len(texts_en)))

        if len(texts_en) != len(texts_fr) or len(texts_en) < 2:
            return [self]
        
        new_chunks = []
        for i in range(len(texts_en)):
            new_chunks.append(Chunk(self.chapter, self.verse, i, texts_en[i], texts_fr[i]))
        
        return new_chunks
    
    def to_data_string(self):
        return f"{self.chapter}_{self.verse}_{0 if (self.chunk_num is None) else self.chunk_num}|{self.text_en.strip()}|{self.text_fr.strip()}"

    @staticmethod
    def from_data_string(line):
        parts = line.strip().split('|')
        details = parts[0].split('_')
        new_chunk = Chunk(chapter=int(details[0]),
                          verse=int(details[1]),
                          chunk_num=int(details[2]),
                          text_en=parts[1],
                          text_fr=parts[2])
        return new_chunk

def strip_line_number(line):
    number = 0
    if(line[0] in "1234567890"):
        cut = line.index(".")
        number = int(line[0:cut])
        line = line[cut+1:].strip()
    
    return number, line

def process_line(line, lang):
    if(lang == 'en'):
        pronunciations = pronunciations_en if lang =='en' else pronunciations_fr
        i = 0
        while i < len(line)-1:
            for pronunciation in pronunciations:
                end = i+len(pronunciation[0])
                if(end > len(line)): continue

                matcher = line[i:end]
                if matcher == pronunciation[0]:
                    line = line[:i]+"["+line[i:end]+"]("+pronunciation[1]+")"+line[end:]

                    i+= len(pronunciation[0])+len(pronunciation[1])+3
            
            i+=1
    
    return line

def flatten(arr):
    target = []
    for c in arr:
        if isinstance(c, list):
            target.extend(c)
        else:
            target.append(c)
    
    return target


if __name__ == '__main__':

    chapter_text_dir = "src/text/"
    chapter_text_dir_dest = "src/chapters_chunked/"

    books_filenames = os.listdir(chapter_text_dir)

    chapter_filenames = os.listdir(chapter_text_dir)
    # chapter_filenames = [chapter_filenames[0]]

    for book_name in books_filenames:
        filepath_fr = f"{chapter_text_dir}{book_name}/chapters_fr/"
        filepath_en = f"{chapter_text_dir}{book_name}/chapters_en/"


        chapter_filenames = os.listdir(filepath_en)

        for filename in chapter_filenames:
            print("Starting "+filename+"...")
            chapter_num = int(filename[-2:])


            chunks_en:[Chunk] = []
            if not (os.path.exists(filepath_en+filename) and os.path.exists(filepath_fr+filename)):
                continue
            
            lines_en = []
            lines_fr = []
            chunks = []

            with open(filepath_en+filename, 'r') as file:
                for l in file:
                    if len(l) > 1:
                        num, line = strip_line_number(l)
                        line = process_line(line, 'en')
                        lines_en.append((num,line))
            
            with open(filepath_fr+filename, 'r') as file:
                for l in file:
                    if len(l) > 1:
                        num, line = strip_line_number(l)
                        line = process_line(line, 'fr')
                        lines_fr.append((num,line))
            

            length = min(len(lines_en), len(lines_fr))

            for i in range(length):
                chunks.append(Chunk(chapter=chapter_num, verse=lines_en[i][0], text_en=lines_en[i][1], text_fr=lines_fr[i][1]))
            
            split_chunks = []
            for i in range(length):
                split_chunks.extend(chunks[i].split_chunk())

            write_dir = chapter_text_dir_dest+book_name+"/"
            os.makedirs(write_dir, exist_ok=True)
            with open(write_dir+filename, 'w', encoding='utf-8') as file: 
                for i in range(len(split_chunks)):
                    # print(split_chunks[i].to_data_string())
                    file.write(split_chunks[i].to_data_string()+"\n")

                