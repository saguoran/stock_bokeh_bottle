import { loadAudio, setAnnouncer, playSounds, setMuted } from "/static/_tests/web_audio_setup.js";

const state = {
    game_ended: false,
    history: [],
    matchHistory: [],
    serve: 0, // 0 or 1
    serveCounter: 2,
    p1: 0,
    p2: 0,
};
const eles = {
    undo_btn: document.querySelector("#undo_btn"),
    start_btn: document.querySelector("#start_btn"),
    p1: document.querySelector("#p1 .score strong"),
    p2: document.querySelector("#p2 .score strong"),
    game_announcement: document.querySelector("#game_announcement strong"),
    serve_marker: document.querySelector("#p1"),
    game_frame: document.querySelector("#game_frame"),
    audio_pre: document.querySelector("pre"),
}

const uiEvents = {
    updateServe: _ => {
        state.serve = 1 - state.serve;
        // console.log("serve: ", state.serve);
        let x = '0';
        if (state.serve) {
            x = '32px';
        }
        requestAnimationFrame(_ => {
            eles.serve_marker.style.setProperty('--marker-x', x);
        });
    },
}
const events = {
    point: x => {
        let audios = [];
        ++state[x];
        eles[x].textContent = state[x];
        if (state.p1 < 12 && state.p2 < 12) {
            audios.push(`${state.p1}`);
            audios.push(`to`);
            audios.push(`${state.p2}`);
        }
        state.history.push([state.p1, state.p2]);
        // check deuce
        if (!state.game_ended) {
            if (state.p1 > 9 && state.p2 > 9 && state.p1 === state.p2) {
                // console.log("deuce");
                eles.game_announcement.textContent = "DEUCE!";
                audios.push('deuce');
            } else if ((state.p1 > 10 || state.p2 > 10) && Math.abs(state.p1 - state.p2) >= 2) {
                audios.push('game_set');
                if (state.p1 > state.p2) {
                    audios.push('player1');
                } else {
                    audios.push('player2');
                }
                eles.game_announcement.textContent = "GAME SET!";
                playSounds(audios);
                state.game_ended = true;
            } else if ((state.p1 > 9 || state.p2 > 9) && Math.abs(state.p1 - state.p2) > 0) {
                // console.log("game point");
                eles.game_announcement.textContent = "GAME POINT!";
                audios.push(`game_point`);
            }
        }

        const total = state.p1 + state.p2;
        if (total % (total < 20 ? 2 : 1) == 0) {
            uiEvents.updateServe();
        }
        if (!state.game_ended) {
            playSounds(audios);
        }
    },
    restart: _ => {
        state.game_ended = false;
        playSounds(['game_start']);
        state.p1 = 0;
        state.p2 = 0;
        state.history = [];
        // console.log(state);
        render();
        if (eles.game_announcement.textContent != "") {
            eles.game_announcement.textContent = "";
        }
    },
    undo: _ => {
        if (state.history.length === 0) { return; }
        let preP1, preP2;
        [preP1, preP2] = state.history.pop();
        const total = preP1 + preP2;
        if (total % (total < 20 ? 2 : 1) == 0) {
            uiEvents.updateServe();
        }
        if (state.history.length === 0) {
            [state.p1, state.p2] = [0, 0];
        } else {
            [state.p1, state.p2] = state.history[state.history.length - 1]
        }
        // console.log(state);
        render();
    }
}

function render() {
    if (eles.p1.textContent != state.p1) {
        eles.p1.textContent = state.p1;
    }
    if (eles.p2.textContent != state.p2) {
        eles.p2.textContent = state.p2;
    }
}
let lastTime = performance.now();
document.addEventListener("pointerdown", e => {
    if (e.target.closest("#p2")) {
        events.point('p2');
    }
    if (e.target.closest("#p1")) {
        events.point('p1');
    }
    if (e.target.closest("#undo_btn")) {
        events.undo();
    }
    if (e.target.closest("#start_btn")) {
        events.restart();
    }
    if (e.target.closest("#excharge_serve")) {
        uiEvents.updateServe();
    }
});
window.addEventListener("keydown", (e) => {
    e.preventDefault();
    // console.log(e);
    if (["d", "ArrowRight"].includes(e.key)) {
        events.point('p2');
    }
    if (["a", "ArrowLeft"].includes(e.key)) {
        events.point('p1');
    }
    if (["w", "ArrowUp"].includes(e.key)) {
        events.restart();
    }
    if (["s", "ArrowDown"].includes(e.key)) {
        events.undo();
    } if (["q"].includes(e.key)) {
        uiEvents.updateServe();
    }
});

function loop(now) {
    const dt = (now - lastTime) / 1000; // seconds since last frame
    lastTime = now;
    // render();
    requestAnimationFrame(loop);
}

requestAnimationFrame(loop);
const announcerSelect = document.getElementById('announcer-select');

// Listen for changes
announcerSelect.addEventListener('change', (event) => {
    const selectedValue = event.target.value;
    // console.log("User chose:", selectedValue);
    if (selectedValue == "") {
        announcer = "";
        setMuted(true);
    } else {
        setAnnouncer(selectedValue);
        setMuted(false);
        playSounds(["intro"]);
    }
});
window.addEventListener("DOMContentLoaded", async () => {
    await loadAudio();
    setMuted(true);
    eles.audio_pre.textContent = "Finished loading Audio."
    // console.log("loaded audio buffer");
});

window.addEventListener("gamepadconnected", (e) => {
    // console.log("A gamepad connected:", `${e.gamepad.id}`);
    if(e.gamepad.id){
        game_frame.style.setProperty("--before-background-color", "limegreen");
        game_frame.style.setProperty("--after-content", `"Connected ${e.gamepad.id}"`);
    }
});
window.addEventListener('gamepaddisconnected', (e) => {
    //out.textContent = `Disconnected:, ${e.gamepad.index}, ${e.gamepad.id}`;
     if(e.gamepad.id){
        game_frame.style.setProperty("--before-background-color", "grey");
        game_frame.style.setProperty("--after-content", `"Disconnected ${e.gamepad.id}"`);
    }
});

let lastFrame = {};
function pollGamepads() {
    const pads = navigator.getGamepads();
    const pad = pads[0];
    if (pad) {
        let pressedBtns = pad.buttons.map((b, i) => (b.pressed ? i : null)).filter((i) => i !== null);
        if (pressedBtns.length) {
            if (!lastFrame[`${pressedBtns[0]}`]) {
                if (pressedBtns[0] === 0) {
                    // p1 gain point
                    events.point('p1');
                } else if (pressedBtns[0] === 3) {
                    // p2 gain point
                    events.point('p2');
                } else if (pressedBtns[0] === 2) {
                    // new match
                    events.restart();
                } else if (pressedBtns[0] === 1) {
                    uiEvents.updateServe();
                } else if (pressedBtns[0] === 9) {
                    events.undo();
                }
                // console.log("button pressed", pressedBtns[0]);
            }
            lastFrame[`${pressedBtns[0]}`] = true;
        } else {
            lastFrame = {};
        }
    }
    requestAnimationFrame(pollGamepads);
}

requestAnimationFrame(pollGamepads);