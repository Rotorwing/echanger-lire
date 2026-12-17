import pymupdf
import os
# from math import floor

parameters = {
    'chapter': {'en':'chapter', 'fr':'chapitre'},
    'font': {'en':{'size':10.3, 'family':'GoudySCldsStd'}, 'fr':{'size':10.5, 'family':['Palatino-Roman', 'Palatino-SC']}},
    'dropCap': {'en':{'size':43.9, 'family':'CentaurMTldsDsp'}, 'fr':{'size':27.9, 'family':'Palatino-Roman'}},
    'chapIntro': {'en':{'size':10.3, 'family':'GoudySCldsStd-Italic'}, 'fr':{'size':10.5, 'family':['Palatino-Italic', 'PalatinoSmCapsItalic']}},
    'bookTitle': {'en':{'size':[25.3,25.6,26], 'family':'CentaurMTldsDsp-Medium'}, 'fr':{'size':15.9, 'family':['Palatino-Roman', 'Palatino-SC']}},
    'headerY': {'en':10, 'fr':26},
}

book_titles = []
with open("src/bookids", 'r') as file:
    for line in file.readlines():
        parts = line.strip().split(',')
        book_titles.append({'titles':parts[1:], 'id':parts[0]})

def get_param(idx, lang):
    return parameters[idx][lang]

def matches_font(span, family, size):
    font_match = False
    if isinstance(family, list) :
        font_match = span['font'] in family
    else :
        font_match = span['font'] == family

    if isinstance(size, list) :
        for s in size:
            size_match = round(span['size']*10) == s*10
            if size_match: break
    else :
        size_match = round(span['size']*10) == size*10

    return font_match and size_match

def is_body(span, param):
    # print(span['text'], span['font'], param('font')['family'], span['size'], param('font')['size'])
    return ( len(span['text'].strip()) > 0 and 
                 matches_font(span, param('font')['family'], param('font')['size']) )

def is_drop_cap(span, param):
    return ( len(span['text']) == 1 and 
                 matches_font(span, param('dropCap')['family'], param('dropCap')['size']) )

def is_chap_heading(span, param):
    return ( len(span['text']) > 1 and 
                 matches_font(span, param('chapIntro')['family'], param('chapIntro')['size']) )

def is_page_header(span, param):
    return span['bbox'][1] < param('headerY')

def read_number(text, start, backwards=False):
    read_num = ""
    read_idx = start
    while (not ( (read_idx >= len(text) and not backwards) or (read_idx < 0 and  backwards) ) ) and \
          (text[read_idx] in '1234567890'):
        if backwards :
            read_num = text[read_idx] + read_num
            read_idx -= 1
        else:
            read_num += text[read_idx]
            read_idx += 1

    if(len(read_num) == 0):
        return None
    try:
        value = int(read_num)
    except ValueError:
        return None
    
    return value

def is_chapter_title(span, param):
    text = span['text'].strip()
    if param('chapter') in text.lower() and len(text) < 12:
        number = read_number(text, len(text)-1, True)
        return number

def is_book_title(span, param):
    return ( len(span['text']) > 0 and 
                 matches_font(span, param('bookTitle')['family'], param('bookTitle')['size']) )

def get_book_id(title):
    for book in book_titles:
        if title in book['titles']:
            return book['id']
    
    return None

def add_to_array(arr, idx, val, default):
    while len(arr) <= idx: arr.append(default)
    arr[idx] += val

def preprocess_line(span):
    line = span['text'].replace('\xa0', '. ').strip('-')
    if 'caps' in span['font'].lower() or '-sc' in span['font'].lower():
        line = line.upper()
    if (not span['text'].endswith('-')) and (not line.endswith(" ")):
        line += " "
    return line

def is_cap(text):
    return text.upper() == text and text.lower() != text

def parse_bom(doc, lang, pages, chapter_write_callback):
    book_id = "1nephi"
    chapters = []
    chapter_num = 1
    verses = []
    verse_num = 1
    param = lambda idx: get_param(idx, lang)
    # printing number of pages in pdf file
    # print(len(reader.pages))

    print(param('font'), param('dropCap'), param('chapIntro'))

    was_drop_cap = False

    # creating a page object
    for pg_num in pages: # 22-27
        page = doc[pg_num]
        blocks = page.get_text("dict")["blocks"]
        for block in blocks:
            if block["type"] == 0:  # text block
                for line in block["lines"]:
                    si = -1
                    spans = line["spans"]
                    while si < len(spans)-1:
                        si += 1
                        span = spans[si]
                        # print(f"{span['text']!r}  font={span['font']}  size={span['size']:.3f}, y={span['bbox'][1]:.3f}")
                        # print(f"{span['text']!r}")


                        if is_page_header(span, param) :
                            continue

                        # Found Boot Title e.g. "The First Book of Nephi"
                        book_title = is_book_title(span, param)
                        if book_title or get_book_id(span['text']): # <- brute force check for title *sigh*
                            title = ""
                            ip = 0
                            while si+ip < len(spans) and is_book_title(spans[si+ip], param):
                                title += spans[si+ip]['text']
                                ip += 1
                            print("STARTING BOOK",title)
                            new_book_id = get_book_id(title)
                            if new_book_id == None:
                                raise ValueError("Book :" + title + " Not Found!")
                            print("BOOK ID",new_book_id)

                            chapter_write_callback(book_id, chapter_num, verses)
                            verses = []
                            verse_num = 1
                            chapter_num = 1

                            book_id = new_book_id

                            si = si+ip-1
                            continue


                        # Found Chapter Title e.g. "Chapter 5"
                        ch_num = is_chapter_title(span, param)
                        if ch_num:
                            print("STARTING CHAPTER", ch_num)
                            # add_to_array(chapters, chapter_num, verses, [])
                            chapter_write_callback(book_id, chapter_num, verses)
                            chapter_num = ch_num

                            verses = []
                            verse_num = 1

                            continue
                        
                        # Found Chapter Into (Italic)
                        if(len(verses) <= 1 and is_chap_heading(span, param)):
                            line = preprocess_line(span)
                            add_to_array(verses, 0, line, "")

                            continue
                        
                        # Found Drop Cap
                        if(is_drop_cap(span, param)):
                            line = "1. "+ preprocess_line(span)
                            add_to_array(verses, verse_num, line, "")
                            was_drop_cap = True

                        # Found normal body text
                        if(is_body(span, param)):
                            # print(f"{span['text']!r}  font={span['font']}  size={span['size']:.3f}")
                            line = preprocess_line(span)

                            # print(f"{line!r}  font={span['font']}  size={span['size']:.3f}")

                            # Check if the drop cap is part of the first word
                            first_word = line.split(" ")[0]
                            if was_drop_cap and is_cap(first_word):
                                verses[verse_num] = verses[verse_num].rstrip()
                                line = first_word.lower() + line[len(first_word):]
                            
                            if len(line.strip()) == 1 and is_cap(line):
                                # print("found cap:|"+line+"|")
                                was_drop_cap = True
                            else:
                                was_drop_cap = False

                            # if was_drop_cap:
                            #     print(first_word.upper(), first_word, first_word.upper() == first_word, "|"+verses[verse_num]+"|")

                            read_num = read_number(line, 0)
                            if read_num : 
                                verse_num = int(read_num)

                                # ensure dot after verse number
                                num_length = len(str(read_num))
                                if line[num_length] != '.' :
                                    line = line[:num_length]+"."+line[num_length:]

                            elif len(verses)-1 < verse_num or len(verses[verse_num]) == 0: line = "1. "+line


                            # print(verse_num, line)

                            add_to_array(verses, verse_num, line, "")

    # add_to_array(chapters, chapter_num, verses, [])
    chapter_write_callback(book_id, chapter_num, verses)
    print(chapters)


def chapter_to_str(chapter_number, verses, lang):
    # output = parameters['chapter'][lang].upper()+" "+ str(chapter_number)+"\n"
    output=""
    for verse in verses:
        output+= verse.strip()+"\n"
    
    return output

def write_chapter_file_en(book, chapter_number, verses):
    if len(verses) == 0:
        return
    
    path = "src/text/{}/chapters_en/".format(book)
    os.makedirs(path, exist_ok=True)
    with open("{}chapter{:02d}".format(path, chapter_number), 'w') as file:
        file.write(chapter_to_str(chapter_number, verses, 'en'))

def write_chapter_file_fr(book, chapter_number, verses):
    if len(verses) == 0:
        return
    
    path = "src/text/{}/chapters_fr/".format(book)
    os.makedirs(path, exist_ok=True)
    with open("{}chapter{:02d}".format(path, chapter_number), 'w') as file:
        file.write(chapter_to_str(chapter_number, verses, 'fr'))


start_page_fr = 17
start_page_en = 22
read_page_count_en = 200
read_page_count_fr = 172



# start_page_fr = 140
# start_page_en = 22
# read_page_count_en = 1
# read_page_count_fr = 30


doc = pymupdf.open("src/input/bom_en.pdf")
parse_bom(doc, 'en',range(start_page_en, start_page_en+read_page_count_en), write_chapter_file_en)

doc = pymupdf.open("src/input/bom_fr.pdf")
parse_bom(doc, 'fr', range(start_page_fr, start_page_fr+read_page_count_fr), write_chapter_file_fr)

# rejoice, and his whole heart was 
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# filled, because of the things which 
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# he had seen, yea, which the Lord 
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]

# :10;  
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# Omni 1:15.   /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# bylon. /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# God, Po
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# wer of. /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# Ne. 26
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# :25 (24–28);  
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# Alma 5:34 (33–36);  
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# Ne. 9
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# :14 (13–14). /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# Ezek. 1:
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# 1;  
#  /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]
# JS—H 1:24 (21–25). /WUNMWI+GoudySCldsStd 967 400 0 [-176, -333, 1571, 967]