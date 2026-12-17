const clips = {};          // name -> Audio
const queue = [];          // Audio objects waiting their turn
let current = null;        // the clip playing now
const audio_settings ={
    "James": {
        "playbackRate": 1.65
    },
    "Mochiko": {
        "playbackRate": 1.7
    }
}
const audio_map ={
    "James":{
        "0": "0.mp3",
        "1": "1.mp3",
        "2": "2.mp3",
        "3": "3.mp3",
        "4": "4.mp3",
        "5": "5.mp3",
        "6": "6.mp3",
        "7": "7.mp3",
        "8": "8.mp3",
        "9": "9.mp3",
        "10": "10.mp3",
        "11": "11.mp3",
        "player1": "player1.mp3",
        "player2": "player2.mp3",
        "to": "to.mp3",
        "deuce": "deuce.mp3",
        "game_set": "game_set.mp3",
        "game_start": "game_start.mp3",
        "game_point": "game_point.mp3",
        "intro": "intro.mp3",
    },
      "Mochiko":{
        "0": "0.wav",
        "1": "1.wav",
        "2": "2.wav",
        "3": "3.wav",
        "4": "4.wav",
        "5": "5.wav",
        "6": "6.wav",
        "7": "7.wav",
        "8": "8.wav",
        "9": "9.wav",
        "10": "10.wav",
        "11": "11.wav",
        "player1": "player1.wav",
        "player2": "player2.wav",
        "to": "to.wav",
        "deuce": "deuce.wav",
        "game_set": "game_set.wav",
        "game_start": "game_start.wav",
        "game_point": "game_point.wav",
        "intro": "intro.wav",
    }
}

export function load(announcer="James", playbackRate = 1.5) {
    let map = audio_map[announcer];
    let folder = "/static/audio_ping_pong/" + announcer;
  for (const [name, file] of Object.entries(map)) {
    const a = new Audio(`${folder}/${file}`);
    a.preload = "auto";
    a.playbackRate = audio_settings[announcer].playbackRate || playbackRate;
    clips[name] = a;
  }
}
let muted = false;

export function setMuted(m) {
  muted = !!m;
  if (muted) stop();                 // silence the clip playing now and clear the queue
}
function playNext() {
  if (current || queue.length === 0) return;
  const audio = queue.shift();
  current = audio;

  const done = () => {                 // ended, failed, or blocked: move on
    audio.onended = audio.onerror = null;
    if (current === audio) current = null;
    playNext();
  };
  audio.onended = audio.onerror = done;
  audio.currentTime = 0;
  audio.play().catch(done);
}


export function say(names, mode = "wait") {
  if (muted) return;                 // <- new: do nothing while muted
  const list = Array.isArray(names) ? names : [names];
  const found = list.map((n) => clips[n]).filter(Boolean);
  if (found.length === 0) return;

  if (mode === "cut") stop();
  queue.push(...found);
  playNext();
}
export function stop() {
  queue.length = 0;
  if (current) {
    const audio = current;
    current = null;
    audio.onended = audio.onerror = null;
    audio.pause();
  }
}
