
const speedPop = document.getElementById('speed-slider-container');

speedPop.addEventListener('toggle', (e) => {
    // console.log(e)
  if (e.newState === 'open') {
    speedPop.style.display = '';
    const btnRect = e.source.getBoundingClientRect();
    const sliderRect = e.target.getBoundingClientRect();
    let left = btnRect.left+btnRect.width/2 - sliderRect.width/2;
    const docWidth = document.body.getBoundingClientRect().width 
    if (left + sliderRect.width > docWidth){
        left -= left + sliderRect.width - docWidth;
    }
    speedPop.style.margin = '0';
    speedPop.style.inset = 'auto';
    speedPop.style.top = `${btnRect.top - btnRect.height - 0}px`;
    speedPop.style.left = `${left}px`;
    speedPop.style.visibility = 'visible';
    speedPop.style.display = '';

    speedPop.querySelector('input').value = e.source.querySelector('.value').innerHTML;

    if (e.source.classList.contains('en')){
        e.target.oninput = (e) => {
            setSpeedEn(e.target.value);
        }
    }else{
        e.target.oninput = (e) => {setSpeedFr(e.target.value)}
    }
  }
  if (e.newState === 'closed') {
    speedPop.style.visibility = 'hidden';
    speedPop.style.display = 'none';

  }
});

setBrowserBooksSection(books);
setBrowserChaptersSection(currentBook);