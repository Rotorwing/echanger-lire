class Book {
    constructor(id, title, chapterCount){
        this.id = id;
        this.title = title;
        this.chapterCount = chapterCount;
    }
}

class Chapter {
    constructor(bookId, fileText){
        this.bookId = bookId;
        this.chunks = []

        this.playOrder_en = []
        this.playOrder_fr = []
        this.playOrder_mixed = []

        for(const line of fileText.split("\n")){
            if (line.length < 2){ continue }
            this.chunks.push(Chunk.fromDataString(bookId, line));
        }

        this._buildPlayOrder();
    }

    _buildPlayOrder(){
        for(let chunk of this.chunks){
            let enId = chunk.getEnID();
            let frId = chunk.getFrID();

            this.playOrder_en.push(enId);
            this.playOrder_fr.push(frId);

            this.playOrder_mixed.push(enId);
            this.playOrder_mixed.push(frId);

        }
    }

    getPlayOrder(mode){
        switch (mode) {
            case 'en':
                return this.playOrder_en;
            case 'fr':
                return this.playOrder_fr;
            default:
                return this.playOrder_mixed;
        }
         
    }

    getIdAfter(id, mode){
        const src = this.getPlayOrder(mode);

        for(let i = 0; i < src.length-1; i++){
            if (src[i] === id){
                return src[i+1];
            }
        }
        return null;
    }
}

class Chunk {
    constructor(bookId, chapter, verse, chunkNumber, text_en, text_fr){
        this.bookId = bookId;
        this.chapter = chapter;
        this.verse = verse;
        this.chunkNumber = chunkNumber;
        this.text_en = text_en;
        this.text_fr = text_fr;
    }

    getDisplayEn(){
        return this._toDisplayText('text_en');
    }

    getDisplayFr(){
        return this._toDisplayText('text_fr');
    }

    getId(){
        // return this.chapter.toString().padStart(2, '0')
        return this.bookId+'_'+this.chapter+'_'+this.verse+'_'+this.chunkNumber;
    }

    getEnID(){
        return this.getId()+'_en';
    }
    getFrID(){
        return this.getId()+'_fr';
    }

    _toDisplayText(key){
        const text = this[key]
        const regex = /\[([^\]]+)\]\([^)]+\)/g;
        let output = text.replace(regex, '$1');
        return output
    }

    static fromDataString(bookId, line){
        this.bookId = bookId;
        const parts = line.trim().split('|');
        const details = parts[0].split('_');

        const new_chunk = new Chunk(bookId,
                                    parseInt(details[0]),
                                    parseInt(details[1]),
                                    parseInt(details[2]),
                                    parts[1],
                                    parts[2]);
        return new_chunk

    }
}

class AudioFile{
    constructor(id){
        this.loaded = false;
        this.id = id;
        this.audio = new Audio();
        this.audio.addEventListener("ended", this._endCallback.bind(this))

        this.endListeners = []
        this.onEndCallback = null;
    }

    clearListeners(){
        this.endListeners = [];
    }

    load(src){
        this.audio.setAttribute('src', src)
        this.audio.load()
        this.clearListeners();
    }

    play(){
        this.audio.play();
    }

    pause(){
        this.audio.pause();
    }

    setSpeed(speed){
        this.audio.playbackRate = speed;
    }

    addEndListener(callback){
        this.endListeners.push(callback);
    }

    getCurrentTime(){
        return this.audio.currentTime;
    }
    jumpToStart(){
        this.audio.currentTime = 0;
    }

    _endCallback(event){
        for(let listener of this.endListeners){
            listener(this);
        }
        if(this.onEndCallback){
            this.onEndCallback(this);
        }
    }
}