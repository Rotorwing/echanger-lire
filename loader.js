class Player {
    constructor() {
        this.audioBasePath = '/echanger-lire/src/audio/'

        this.audioStorage = []
        this.audioStorageIndex = 0;
        this.preloadCount = 4;

        this._buildAudioStorage(10);

        this.activeChapter = null;
        this.activeReadMode = 'mixed';
        // this.activeVerse = null;
        // this.activeChunk = null;

        this.chunkPlaylist = [];
        this.activeAudioFile = null;

        this.onPlayChunkCallback = null;
        this.onChunkDoneCallback = null;

        this.speedEn = 1.0;
        this.speedFr = 1.0;
    }

    _incrementStorageIndex(){
        const old = this.audioStorageIndex;
        this.audioStorageIndex = (this.audioStorageIndex + 1) % this.audioStorage.length;
        return old
    }

    _buildAudioStorage(count){
        for(let i = 0 ; i < count; i ++){
            this.audioStorage.push(new AudioFile(null))
        }
    }

    getLoadedAudioFileById(id){
        for(const file of this.audioStorage){
            if(file.id === id){
                return file
            }
        }
        return null;
    }
    async getAudioFileById(id){
        let loaded = this.getLoadedAudioFileById();
        if (loaded){
            return Promise.resolve(loaded);
        }
        return this._fetchAudioFile(id);
    }

    async loadChunkAudio(chunk){
        return await Promise.all([
            this._fetchAudioFile(chunk.getEnID()),
            this._fetchAudioFile(chunk.getFrID())
        ]);
    }

    async preloadFromPlaylist(){
        let promises = []
        for(let i = 0; i < this.preloadCount && i < this.chunkPlaylist.length; i++){
            const id = this.chunkPlaylist[i];
            promises.push(this.getAudioFileById(id));
        }
        return Promise.all(promises);
    }

    async loadChapter(bookId, chapterNumber) {
        try {
            const chapterStr = chapterNumber.toString().padStart(2, '0')
            const response = await fetch("/echanger-lire/chapters_chunked/"+bookId+"/chapter"+chapterStr);
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            return await response.text().then((text) => {
                const chapter =new Chapter(bookId, text);
                this.activeChapter = chapter;
                console.log("loaded chapter: ",chapter);
                return chapter;
            });
        } catch (error) {
            console.error(error);
        }
    }

    async _fetchAudioFile(id){
        const audioFile = this.audioStorage[this._incrementStorageIndex()];
        audioFile.id = id;
        const parts = id.split('_');
        const bookId = parts[0];
        const filename = parts.slice(1).join('_');
        audioFile.load(this.audioBasePath+bookId+"/"+filename+'.mp3')
        
        return new Promise((resolve, reject) => {
            audioFile.audio.addEventListener("canplay", (event) => {
                audioFile.loaded=true
                resolve(audioFile)
            });
        });
    }

    _addDefaultEndListener(audioFile){
        //.addEndListener(
        audioFile.onEndCallback = (()=> {
            this.playNext();
            this._callCallback(this.onChunkDoneCallback);
        }).bind(this);
    }

    _callCallback(callback, ...args){
        if (callback){
            callback(...args);
        }
    }

    _playFile(audioFile){
        this.activeAudioFile?.pause();
        this.activeAudioFile = audioFile;
        this._addDefaultEndListener(audioFile);
        audioFile.setSpeed(audioFile.id.includes('en') ? this.speedEn : this.speedFr);
        audioFile.play();
    }

    async playChapter(chapter, startId){
        this.activeChapter = chapter;
        let ids = chapter.getPlayOrder(this.activeReadMode);

        if(startId){
            let index = ids.indexOf(startId);
            if (index == -1){ throw Error("start id:"+startId+"not found in "+ids) }
            ids = ids.slice(index);
        }

        this.chunkPlaylist = ids;
        // console.log("playChapter", chapter, startId, this.chunkPlaylist);

        this.playNext();
    }

    async playNext(){
        const nextId = this.chunkPlaylist.shift();
        if(nextId){
            const nextFile = await this.getAudioFileById(nextId);
            this._addDefaultEndListener(nextFile);

            this._callCallback(this.onPlayChunkCallback, nextFile.id);
            this._playFile(nextFile);

            this.preloadFromPlaylist();
        }
    }

    pause(){
        if(this.activeAudioFile){
            this.activeAudioFile.pause();
        }
    }

    resume(){
        if(this.activeAudioFile){
            this.activeAudioFile.play();
        }else{
            this.playChapter(this.activeChapter);
        }
    }

    skipForward(){
        this.this.playNext();
    }

    skipBack(){
        let ids = this.activeChapter.getPlayOrder(this.activeReadMode);
        let index = ids.indexOf(this.chunkPlaylist[0]);

        // If more than one second into the track go back to it's beginning
        if(this.activeAudioFile.getCurrentTime() > 1.0){
            this.activeAudioFile.jumpToStart();
        }else{

            if(index < 2){
                throw Error("No track before (index = "+index+")")
            }
            let startId = ids[index-2]
            this.playChapter(this.activeChapter, startId);
        }
    }

    setSpeedEn(speed){
        this.speedEn = speed;
        if(this.activeAudioFile?.id?.includes('en')){
            this.activeAudioFile.setSpeed(speed);
        }
    }
    setSpeedFr(speed){
        this.speedFr = speed;
        if(this.activeAudioFile?.id?.includes('fr')){
            this.activeAudioFile.setSpeed(speed);
        }
    }

    purgeActive(){
        this.activeAudioFile?.pause();
        this.activeAudioFile = null;
        this.activeChapter = null;
    }
}
