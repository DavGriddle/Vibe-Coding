// Web version of Hangman with Wordle second-chance
(() => {
  const EASY_WORDS = [
    "APPLE","TABLE","CHAIR","PIZZA","HOUSE","MOUSE","WATER","PLANT","PHONE","SMILE","CLOUD","MUSIC","CANDY","BREAD","LIGHT","HEART","GRASS","BERRY","STONE","HONEY"
  ];
  const NORMAL_WORDS = ["ORANGE","WINDOW","PLANET","BRIDGE","POCKET","GARDEN","ANIMAL","BUTTON","PEOPLE","SILVER","FOLDER","MARKET","JOURNEY","CIRCLE","STREAM","LASERS","NUMBER","SCHOOL","TRAVEL","CENTER"]
  const HARD_WORDS = ["TRIANGLE","MYSTICAL","FRAGMENT","NOTEBOOK","ELEPHANT","AVALANCHE","HORIZONS","HARMONIC","WHISPERED","LABYRINTH","MOONLIGHT","FIREFLIES","DIAGRAMS","TANGENTIAL","SAPPHIRE","CATACLYSM","GALACTICS","GEARSHIFT","SNOWFLAKE","PLAYWRIGHT"]
  const SUPER_HARD_WORDS = ["EXTRAORDINARY","PHOTOSPHERE","CONSEQUENTLY","MISUNDERSTOOD","INTERGALACTIC","HYPERDYNAMIC","CONFIGURATION","AUTHENTICALLY","UNCHARITABLE","INCOMPREHENSIBLE","MULTIDIMENSIONAL","REVOLUTIONARY","HYPERSENSITIVE","TRANSFORMATION","DISPROPORTIONATE","MISCALCULATION","NEUROTRANSMITTER","PSYCHOTHERAPIST","ELECTROMAGNETIC","UNCONSTITUTIONAL"]
  const WORDLE_WORDS = ["APPLE","SOLAR","EARTH","NIGHT","LIGHT","SOUND","BRAVE","CRANE","GHOST","PLANT","MONEY","SMILE","WATER","STONE","CLOUD","MUSIC","STARS","PARTY","SWEET","GAMES"]

  const DIFFICULTIES = {
    "EASY": { words: EASY_WORDS, max_wrong: 10 },
    "NORMAL": { words: NORMAL_WORDS, max_wrong: 8 },
    "HARD": { words: HARD_WORDS, max_wrong: 8 },
    "SUPER HARD": { words: SUPER_HARD_WORDS, max_wrong: 6 }
  };

  // DOM refs
  const titleScreen = document.getElementById('title-screen');
  const wordArea = document.getElementById('word-area');
  const wrongLetters = document.getElementById('wrong-letters');
  const keyboard = document.getElementById('keyboard');
  const difficultyLabel = document.getElementById('difficulty');
  const messageLabel = document.getElementById('message');
  const remainingLabel = document.getElementById('remaining');
  const gallowsCanvas = document.getElementById('gallows');
  const ctx = gallowsCanvas.getContext('2d');

  const wordleScreen = document.getElementById('wordle-screen');
  const wordleGrid = document.getElementById('wordle-grid');
  const wordleKeyboard = document.getElementById('wordle-keyboard');
  const wordleExit = document.getElementById('wordle-exit');

  // Game state
  let currentDifficulty = null;
  let secretWord = '';
  let guessedLetters = new Set();
  let correctLetters = new Set();
  let wrongGuesses = 0;
  let maxWrongAllowed = 0;

  // Wordle state
  let usedWordleBonus = false;
  let wordleSolution = '';
  let wordleGuesses = [];
  let wordleCurrent = '';

  function chooseWord(diff) {
    const arr = DIFFICULTIES[diff].words;
    return arr[Math.floor(Math.random()*arr.length)];
  }

  function startGame(diff){
    currentDifficulty = diff;
    secretWord = chooseWord(diff);
    guessedLetters = new Set();
    correctLetters = new Set();
    wrongGuesses = 0;
    maxWrongAllowed = DIFFICULTIES[diff].max_wrong;
    titleScreen.classList.add('hidden');
    updateUI();
  }

  function resetToTitle(){
    titleScreen.classList.remove('hidden');
    wordleScreen.classList.add('hidden');
    messageLabel.textContent = '';
    difficultyLabel.textContent = 'Difficulty: -';
    secretWord = '';
    clearCanvas();
    updateUI();
  }

  function updateUI(){
    difficultyLabel.textContent = currentDifficulty ? ('Difficulty: ' + currentDifficulty) : 'Difficulty: -';
    remainingLabel.textContent = currentDifficulty ? (`Remaining: ${maxWrongAllowed - wrongGuesses}`) : '';

    // word tiles
    wordArea.innerHTML = '';
    for(let i=0;i<secretWord.length;i++){
      const ch = secretWord[i];
      const div = document.createElement('div');
      div.className = 'tile' + (correctLetters.has(ch) || currentDifficulty===null ? '' : ' hidden');
      div.dataset.index = i;
      div.textContent = (correctLetters.has(ch) || currentDifficulty===null) ? ch : '';
      wordArea.appendChild(div);
    }

    // wrong letters
    const wrongOnly = Array.from(guessedLetters).filter(x=>!correctLetters.has(x)).sort();
    wrongLetters.textContent = wrongOnly.length ? ('Wrong: ' + wrongOnly.join(' ')) : '';

    // keyboard
    keyboard.innerHTML = '';
    const rows = ['QWERTYUIOP','ASDFGHJKL','ZXCVBNM'];
    rows.forEach((r,ri)=>{
      const row = document.createElement('div'); row.className='key-row';
      for(const ch of r){
        const k = document.createElement('div'); k.className='key'; k.textContent = ch;
        if(guessedLetters.has(ch)) k.classList.add('disabled');
        k.onclick = ()=>{ if(!k.classList.contains('disabled')){guessLetter(ch); k.classList.add('disabled');} }
        row.appendChild(k);
      }
      keyboard.appendChild(row);
    });

    drawGallows();
  }

  function guessLetter(letter){
    letter = letter.toUpperCase();
    if(guessedLetters.has(letter)) return;
    guessedLetters.add(letter);
    if(secretWord.includes(letter)){
      correctLetters.add(letter);
      // reveal
      updateUI();
      // check win
      const all = Array.from(secretWord).every(c=>correctLetters.has(c));
      if(all){ messageLabel.textContent='You Win!'; }
    } else {
      wrongGuesses++;
      if(wrongGuesses>=maxWrongAllowed){
        if(!usedWordleBonus){ startWordle(); } else { messageLabel.textContent='Game Over'; }
      }
      updateUI();
    }
  }

  function drawGallows(){
    clearCanvas();
    const w = gallowsCanvas.width, h=gallowsCanvas.height;
    ctx.strokeStyle='#111'; ctx.lineWidth=6; ctx.beginPath(); ctx.moveTo(40,h-40); ctx.lineTo(220,h-40); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(120,h-40); ctx.lineTo(120,20); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(120,20); ctx.lineTo(260,20); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(260,20); ctx.lineTo(260,60); ctx.stroke();

    // parts
    const parts = Math.min(wrongGuesses, maxWrongAllowed);
    if(parts>=1){ ctx.beginPath(); ctx.arc(260,100,30,0,Math.PI*2); ctx.stroke(); }
    if(parts>=2){ ctx.beginPath(); ctx.moveTo(260,130); ctx.lineTo(260,210); ctx.stroke(); }
    if(parts>=3){ ctx.beginPath(); ctx.moveTo(260,150); ctx.lineTo(220,180); ctx.stroke(); }
    if(parts>=4){ ctx.beginPath(); ctx.moveTo(260,150); ctx.lineTo(300,180); ctx.stroke(); }
    if(parts>=5){ ctx.beginPath(); ctx.moveTo(260,210); ctx.lineTo(230,260); ctx.stroke(); }
    if(parts>=6){ ctx.beginPath(); ctx.moveTo(260,210); ctx.lineTo(290,260); ctx.stroke(); }
  }

  function clearCanvas(){ ctx.clearRect(0,0,gallowsCanvas.width,gallowsCanvas.height); }

  // Wordle
  function startWordle(){
    usedWordleBonus = true; // ensure only once
    wordleSolution = WORDLE_WORDS[Math.floor(Math.random()*WORDLE_WORDS.length)];
    wordleGuesses=[]; wordleCurrent='';
    wordleScreen.classList.remove('hidden');
    renderWordle();
  }

  function getWordleColors(guess, solution){
    guess = guess.toUpperCase(); solution = solution.toUpperCase();
    const colors = Array(5).fill('gray');
    const remaining = {};
    for(let i=0;i<5;i++){ if(guess[i]===solution[i]){ colors[i]='green'; } else { remaining[solution[i]]=(remaining[solution[i]]||0)+1; }}
    for(let i=0;i<5;i++){ if(colors[i]==='green') continue; if(remaining[guess[i]]>0){ colors[i]='yellow'; remaining[guess[i]]--; }}
    return colors;
  }

  function renderWordle(){
    // grid
    wordleGrid.innerHTML='';
    for(let r=0;r<6;r++){
      const line = document.createElement('div');
    }
    for(let r=0;r<6;r++){
      const row = [];
      for(let c=0;c<5;c++){
        const div = document.createElement('div'); div.className='wtile';
        let ch='';
        if(r<wordleGuesses.length){ ch = wordleGuesses[r][c]; const cols = getWordleColors(wordleGuesses[r], wordleSolution); div.classList.add(cols[c]); }
        else if(r===wordleGuesses.length){ ch = wordleCurrent[c]||''; }
        div.textContent = ch;
        wordleGrid.appendChild(div);
      }
    }

    // keyboard
    wordleKeyboard.innerHTML='';
    const rows = ['QWERTYUIOP','ASDFGHJKL','ZXCVBNM'];
    const status = {};
    for(const g of wordleGuesses){ const cols = getWordleColors(g, wordleSolution); for(let i=0;i<5;i++){ const ch=g[i]; if(status[ch]==='green') continue; if(cols[i]==='green') status[ch]='green'; else if(cols[i]==='yellow') status[ch]=status[ch]||'yellow'; else status[ch]=status[ch]||'gray'; }}
    for(const r of rows){ const row = document.createElement('div'); row.className='kb-row'; for(const ch of r){ const k = document.createElement('div'); k.className='kb-key'; k.textContent=ch; if(status[ch]) k.classList.add(status[ch]); k.onclick = ()=>{ onWordleKey(ch); }; row.appendChild(k);} wordleKeyboard.appendChild(row);}  
  }

  function onWordleKey(ch){
    if(wordleCurrent.length<5) wordleCurrent+=ch;
    renderWordle();
  }

  function submitWordle(){
    if(wordleCurrent.length!==5) return;
    const guess = wordleCurrent.toUpperCase();
    wordleGuesses.push(guess);
    wordleCurrent='';
    if(guess===wordleSolution){ maxWrongAllowed+=3; wordleScreen.classList.add('hidden'); updateUI(); }
    else if(wordleGuesses.length>=6){ wordleScreen.classList.add('hidden'); messageLabel.textContent='Game Over'; }
    renderWordle();
  }

  // handle keyboard events for wordle
  document.addEventListener('keydown',(ev)=>{
    if(wordleScreen.classList.contains('hidden')) return;
    if(ev.key.length===1 && /[a-zA-Z]/.test(ev.key)){
      if(wordleCurrent.length<5) wordleCurrent+=ev.key.toUpperCase(); renderWordle();
    } else if(ev.key==='Backspace'){
      wordleCurrent = wordleCurrent.slice(0,-1); renderWordle();
    } else if(ev.key==='Enter'){
      submitWordle();
    }
  });

  wordleExit.onclick = ()=>{ wordleScreen.classList.add('hidden'); messageLabel.textContent='Game Over'; };

  // wire difficulty buttons
  document.querySelectorAll('button.diff').forEach(b=>{ b.onclick=()=>startGame(b.dataset.diff); });

  // initial
  updateUI();
})();