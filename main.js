const player = new Player();
let currentChapterNumber = 1;
let books = [
    new Book('1nephi', "1 Nephi", 22),
    new Book('2nephi', "2 Nephi", 33),
    new Book('jacob', "Jacob", 7),
    new Book('enos', "Enos", 1),
    new Book('jacob', "Jacob", 7),
    new Book('jarom', "Jarom", 1),
    new Book('omni', "Omni", 1),
]
let currentBook = new Book('1nephi', "1 Nephi", 5);
let currentChapter = null;

function setTextArea(chapter){
    // console.log(chapter)
    const textArea = document.querySelector('#text-area');
    while (textArea.firstChild){
        textArea.removeChild(textArea.firstChild);
    }

    let verseWrapper = createVerseWrapper();
    let currentVerse = 0;
    for(const chunk of chapter.chunks){

        if (chunk.verse != currentVerse){
            textArea.appendChild(verseWrapper);
            verseWrapper = createVerseWrapper(chunk.verse);
            currentVerse = chunk.verse
        }

        const chunkSpanEn = createChunkSpan(chunk, 'en');
        chunkSpanEn.innerText = chunk.getDisplayEn();
        verseWrapper.appendChild(chunkSpanEn);


        const chunkSpanFr = createChunkSpan(chunk, 'fr');
        chunkSpanFr.innerText = chunk.getDisplayFr();
        verseWrapper.appendChild(chunkSpanFr);
    }

    textArea.appendChild(verseWrapper);
}

function setBrowserBooksSection(books){
    const listElement = document.querySelector('#browser-page-book .book-list');
    while (listElement.firstChild){
        listElement.removeChild(listElement.firstChild);
    }
    for (const book of books){
        const item = document.createElement('li');
        item.dataset.id = book.id;
        item.innerText = book.title;

        item.onclick = (e)=>{
            browsBook(e.target.dataset.id);
        }
        listElement.appendChild(item);
    }
}
function setBrowserChaptersSection(book){
    const listElement = document.querySelector('#browser-page-chapter .chapter-list');
    while (listElement.firstChild){
        listElement.removeChild(listElement.firstChild);
    }
    for (let i = 1; i <= book.chapterCount; i++){
        const item = document.createElement('li');
        item.dataset.bookId = book.id;
        item.dataset.chapter = i;
        item.innerText = "Chapter " + i;
        
        item.onclick = (e) => {
            closeBrowser();
            loadChapter(e.target.dataset.chapter, e.target.dataset.bookId);
        }
        listElement.appendChild(item);
    }

    document.querySelector('#browser-page-chapter .browser-page-book-title').innerText = book.title;
}

function browsBook(id){
    setBrowserPage(2);
    openBrowser();
    for (const book of books){
        if (book.id === id){
            console.log("reading book",book);
            setBrowserChaptersSection(book);
            return;
        }
    }
}
function browserBack(){
    const currentPage = getBrowserPage();
    console.log("going back from" + currentPage)
    if(currentPage == null || currentPage <= 1){ return }
    setBrowserPage(currentPage-1)
}
function getBrowserPage(){
    return document.getElementById('browser-pages').dataset.page;
}
function setBrowserPage(page){
    const browser = document.getElementById('browser-pages');
    for (let cl of browser.classList){
        if (cl.startsWith('page')){
            browser.classList.remove(cl);
        }
    }
    browser.classList.add('page'+page);
    browser.dataset.page = page;
}

function openBrowser(){
    document.getElementById('browser-section').classList.add('open');
}
function closeBrowser(){
    document.getElementById('browser-section').classList.remove('open');
}

function updateTitle(){
    const e = document.getElementById("book-title");
    e.innerText = currentBook.title+" Chapter "+currentChapterNumber
}

function createVerseWrapper(verseNumber){
    const verseWrapper = document.createElement('p');
        verseWrapper.classList.add('verse')
    if(verseNumber > 0){
        verseWrapper.appendChild(createVerseNumberSpan(verseNumber))
    }else{
        verseWrapper.classList.add('verse-intro')
    }
    return verseWrapper;
}


function createChunkSpan(chunk, lang='en'){
    const id = (lang === 'en') ? chunk.getEnID() : chunk.getFrID();
    const chunkSpan = document.createElement('span');
    chunkSpan.classList.add('chunk');
    chunkSpan.classList.add(lang);
    chunkSpan.id = id;
    chunkSpan.addEventListener('click', () => {
        document.getElementsByClassName('control-button playpause')[0].classList.replace('play', 'pause');
        player.playChapter(currentChapter, id);
    });
    return chunkSpan;
}

function createVerseNumberSpan(verseNumber){
    const vnSpan = document.createElement('span');
    vnSpan.classList.add('verse-number')
    vnSpan.innerText = verseNumber+"."
    return vnSpan;
}
function findBook(id){
    for(const book of books){
        if (book.id === id){
            return book;
        }
    }
    return null;
}

async function loadChapter(chapterNumber, bookId){
    const element = document.querySelector('.control-button.playpause');
    element?.classList.replace('pause', 'play');

    if(bookId){
        currentBook = findBook(bookId);
        if(!currentBook){
            throw new Error("Book not found with id: "+id)
        }
    }
    currentChapterNumber = chapterNumber;
    player.purgeActive();
    let chapter = await player.loadChapter(currentBook.id, chapterNumber);
    currentChapter = chapter;
    console.log("loaded chapter:" + chapterNumber);
    setTextArea(chapter);
    updateTitle();
    return chapter;
}

var currentHighlight = null;

function setHighlight(id){
    if (currentHighlight){
        currentHighlight.classList.remove('highlight')
    }
    const newEl = document.getElementById(id);
    if(!newEl){ return -1; }
    newEl.classList.add('highlight');
    currentHighlight = newEl;
}

function onPlayPauseClick(element){
    if (element.classList.contains('play')){
        element.classList.replace('play', 'pause');
        play();
    }else{
        element.classList.replace('pause', 'play');
        pause();
    }
}
function onSkipBClick(element){
    skipBack();
}
function onSkipFClick(element){
    skipForward();
}
function onSkipBCClick(element){
    skipBackChapter();
}
function onSkipFCClick(element){
    skipForwardChapter();
}
function pause(){
    player.pause();
}

function play(){
    player.resume();
}
function skipBack(){
    player.skipBack();
}
function skipForward(){
    player.skipForward();
}
function skipBackChapter(){
    if(currentChapterNumber == 1){ return }
    loadChapter(currentChapterNumber - 1);
}
function skipForwardChapter(){
    if(currentChapterNumber == currentBook.chapterCount){ return }
    loadChapter(currentChapterNumber + 1);
}

function setSpeedEn(speed){
    document.querySelector('.speed-button.en .value').innerHTML = speed;
    player.setSpeedEn(speed);
}

function setSpeedFr(speed){
    document.querySelector('.speed-button.fr .value').innerHTML = speed;
    player.setSpeedFr(speed);
}

player.onPlayChunkCallback = (id) => {
    console.log("onPlayChunkCallback", id);
    setHighlight(id);
}


// let chapter;
// let ad1;
// let ad2;

// loadChapter(2).then((ch) => {
//     chapter = ch;
//     loader.loadChunkAudio(chapter.chunks[5]).then(([a1,a2]) => {
//         ad1 = a1;
//         ad2 = a2;
//     });
// });

loadChapter(currentChapterNumber);