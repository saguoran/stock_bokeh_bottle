const audioCtx = new AudioContext();
async function getFile(audioContext, filepath) {
  const response = await fetch(filepath);
  const arrayBuffer = await response.arrayBuffer();
  const audioBuffer = await audioContext.decodeAudioData(arrayBuffer);
  return audioBuffer;
}

async function setupSample(filePath) {
  const sample = await getFile(audioCtx, filePath);
  return sample;
}
let audioBuffers = {};
let announcer = "Mochiko";
// let announcer = "James";
export function setAnnouncer(announ){
  announcer = announ;
}
export async function loadAudio(){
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
audioBuffers[announcer] = {};
for (const announ of ["James", "Mochiko"]) {
  audioBuffers[announ] = {};
   for (const [name, file] of Object.entries(audio_map[announ])) {
       const sample = await setupSample(`/static/audio_ping_pong/${announ}/${file}`);
      audioBuffers[announ][name] = sample;
  }
}
 
  // console.log(audioBuffers);
}


function playSample(audioBuffer, time, playbackRate) {
  const sampleSource = new AudioBufferSourceNode(audioCtx, {
    buffer: audioBuffer,
    playbackRate,
  });
  sampleSource.connect(audioCtx.destination);
  sampleSource.start(time);
  return sampleSource;
}


export function playSound(){
  playSample(audioBuffers[announcer]['intro'], 0, 2);
}
let activeSources = [];

function stopCurrentPlayback() {
  for (const src of activeSources) {
    try {
      src.stop();
      src.disconnect();
    } catch {
      // Ignore if already finished or not yet started
    }
  }
  activeSources = [];
}
let muted = false;
export function setMuted(m){
  muted =!!m;
}
export async function playSounds(sounds, playbackRate=1){
  stopCurrentPlayback();
  if (muted||!sounds.length) return;
  if (audioCtx.state === 'suspended') {
    await audioCtx.resume();
  }
  const nextSources = [];
  activeSources = nextSources;
  let time = audioCtx.currentTime;
  for (const sound of sounds) {
      let buffer = audioBuffers[announcer][sound];
      // console.log(buffer);
      let sampleSource = new AudioBufferSourceNode(audioCtx, {
        buffer: buffer,
        playbackRate,
      });
      sampleSource.connect(audioCtx.destination);
      sampleSource.start(time);
      nextSources.push(sampleSource);
      time += buffer.duration / playbackRate;
  }
}