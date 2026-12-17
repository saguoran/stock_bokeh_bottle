import { loadAudio, setAnnouncer, playSounds, setMuted } from "/static/web_audio_setup.js";
const game_init = {
    game_start: false,
    history: [],
    matchHistory: [],
    servingPlayer: 0,
    serveCounter: 2,
};
let game_state = Object.assign({}, game_init);
// let annoncer = "Mochiko"; // James, Mochiko
const p1_card = document.querySelector("#p1");
const p2_card = document.querySelector("#p2");
const p1_score = p1_card.querySelector("#p1 .score");
const p2_score = p2_card.querySelector("#p2 .score");
const game_announcement = document.querySelector("#game_announcement");
const undo_btn = document.querySelector("#undo_btn");
const start_btn = document.querySelector("#start_btn");
const start_btn_overlay = document.querySelector("#start_btn_overlay");
const game_result = start_btn_overlay.querySelector("p");
const sever_marker = document.querySelector("#sever_marker");

function getP1Score() {
    if (game_state.history.length)
        return game_state.history[game_state.history.length - 1][0];
    else return 0;
}
function getP2Score() {
    if (game_state.history.length)
        return game_state.history[game_state.history.length - 1][1];
    else return 0;
}
let buildAudio = [];
function updateFrame() {
    if (!game_state.game_start) {
        return;
    }
    // piant score
    let p1Score = getP1Score();
    let p2Score = getP2Score();
    p1_score.textContent = p1Score;
    p2_score.textContent = p2Score;
    if (game_state.history.length > 0) {
        if (undo_btn.hasAttribute("disabled")) {
            undo_btn.removeAttribute("disabled");
        }
    } else {
        undo_btn.setAttribute("disabled", "");
    }
    // deuce
    if (p1Score >= 10 && p2Score >= 10 && p2Score === p1Score) {
        game_announcement.textContent = "DEUCE";
        game_state.serveCounter = 1;
        console.log("deuce");
        // say("deuce");
        buildAudio.push("deuce");
    }
    // p1
    else if (p1Score >= 10 && p1Score > p2Score) {
        // game over p1 win
        if (p1Score > 10 && p1Score - p2Score >= 2) {
            game_result.textContent = "GAME SET! WINNER IS PLAYER 1!";
            game_state.game_start = false;
            game_state.matchHistory.push([p1Score, p2Score]);
            start_btn_overlay.style.display = "flex";
            // say(["game_set", "player1"], "cut");
            buildAudio=buildAudio.concat(["game_set", "player1"]);
        }
        // game point
        else if (p1Score - p2Score >= 1) {
            game_announcement.textContent = "GAME POINT!";
            console.log("p1 game point");
            // say("game_point");
            buildAudio.push("game_point");
        }
    } else if (p2Score >= 10) {
        // game over p2 win
        if (p2Score > 10 && p2Score - p1Score >= 2) {
            game_state.game_start = false;
            game_state.matchHistory.push([p1Score, p2Score]);
            start_btn_overlay.style.display = "flex";
            game_result.textContent = "GAME SET! WINNER IS PLAYER 2!";
            buildAudio=buildAudio.concat(["game_set", "player2"])
        }// game point
        else if (p2Score - p1Score >= 1) {
            game_announcement.textContent = "GAME POINT!";
            console.log("p2 game point");
            buildAudio.push("game_point");
        }
    }
    if(buildAudio.length){
        console.log(buildAudio);
        playSounds(buildAudio);
    }


}
let inputState = {
    "exchange_serve": false,
    "game_start": false,
    "undo_last_point": false,
    "exchange_serve": false,
    "p1_gain_point": false,
    "p2_gain_point": false,
}
document.addEventListener('click', event => {
    if (event.target.closest("#excharge_serve")) {
        inputState.exchange_serve = true;
    }
    if (event.target == start_btn) {
        inputState.game_start = true;
    }
    if (event.target.closest("#undo_btn")) {
        inputState.undo_last_point = true;
    }
    if (event.target.closest("#p1")) {
        inputState.p1_gain_point = true;
    }
    if (event.target.closest("#p2")) {
        inputState.p2_gain_point = true;
    }
});


const announcerSelect = document.getElementById('announcer-select');

// Listen for changes
announcerSelect.addEventListener('change', (event) => {
    const selectedValue = event.target.value;
    console.log("User chose:", selectedValue);
    if (selectedValue == "") {
        announcer = "";
        setMuted(true);
    } else {
        setAnnouncer(selectedValue);
        playSounds(["intro"]);
    }
});

const opponentSelect = document.getElementById('opponent-select');
document.querySelector("#p2 .player").textContent = opponentSelect.value;
// Listen for changes
opponentSelect.addEventListener('change', (event) => {
    const selectedValue = event.target.value;
    console.log("User chose:", selectedValue);
    document.querySelector("#p2 .player").textContent = selectedValue;
});


const out = document.getElementById("pad");
out.textContent = "stat";
window.addEventListener("gamepadconnected", (e) => {
    console.log("A gamepad connected:");

    out.textContent = `${e.gamepad.id}`;
});

window.addEventListener('gamepaddisconnected', (e) => {
    //out.textContent = `Disconnected:, ${e.gamepad.index}, ${e.gamepad.id}`;
});
let lastFrame = {};
// Iphone Safari Joy Con left maping
//             -: 9 
//     14
// 13      12
//     15
//                 SL: 4 
//     1
// 0       3
//     2           SR: 5
// 0: play1 gain point
// 3: play2 gain point
// 2: start game
// 1: exchange serve
// 9: undo
function pollGamepads() {
    const pads = navigator.getGamepads();
    const pad = pads[0];
    if (pad) {
        let pressedBtns = pad.buttons.map((b, i) => (b.pressed ? i : null)).filter((i) => i !== null);
        if (pressedBtns.length) {
            if (!lastFrame[`${pressedBtns[0]}`]) {
                if (pressedBtns[0] === 0) {
                    // p1 gain point
                    inputState.p1_gain_point = true;
                } else if (pressedBtns[0] === 3) {
                    // p2 gain point
                    inputState.p2_gain_point = true;
                } else if (pressedBtns[0] === 2) {
                    // new match
                    inputState.game_start = true;
                } else if (pressedBtns[0] === 1) {

                    inputState.exchange_serve = true;
                } else if (pressedBtns[0] === 9) {
                    inputState.undo_last_point = true;
                }
                console.log("button pressed", pressedBtns[0], inputState);
            }
            lastFrame[`${pressedBtns[0]}`] = true;
        } else {
            lastFrame = {};
        }

    }
    if (!Object.values(inputState).every(x => x == false)) {
        let p1Score = getP1Score();
        let p2Score = getP2Score();
        buildAudio = [];
        if((inputState.p1_gain_point||inputState.p2_gain_point)&& game_state.game_start){
            if(inputState.p1_gain_point){p1Score++;}
            if(inputState.p2_gain_point){p2Score++;}
            game_state.history.push([p1Score, p2Score]);
            game_state.serveCounter--;
            if(p1Score<12&&p2Score<12){
            if (game_state.servingPlayer === 0) {
                buildAudio = buildAudio.concat([`${p1Score}`, "to", `${p2Score}`]);
            } else {
                buildAudio = buildAudio.concat([`${p2Score}`, "to", `${p1Score}`]);
            }}
            inputState.p1_gain_point = false;
            inputState.p2_gain_point = false;
        } else if (inputState.exchange_serve && game_state.game_start) {
            game_state.serveCounter = 0;
            inputState.exchange_serve = false;
        } else if (inputState.game_start) {
            game_state.history = [];
            game_state.serveCounter = 2;
            game_state.game_start = true;
            console.log("game start", game_state);
            start_btn_overlay.style.display = "none";
            game_announcement.textContent = "";
            inputState.game_start = false;
            buildAudio.push("game_start");
            // say(["game_start"], "cut");
        } else if (inputState.undo_last_point && game_state.game_start) {
            game_state.history.pop();
            inputState.undo_last_point = false;
        }
        if (game_state.serveCounter === 0) {
            game_state.servingPlayer = 1 - game_state.servingPlayer;
            if (game_state.servingPlayer === 0) {
                sever_marker.style.transform = "translateX(0)";
            } else {
                sever_marker.style.transform = "translateX(45vw)";
            }
            if (p1Score >= 10 && p2Score >= 10) {
                game_state.serveCounter = 1;
            } else {
                game_state.serveCounter = 2;
            }
        }
        updateFrame();
    }
    requestAnimationFrame(pollGamepads);
}

requestAnimationFrame(pollGamepads);
window.addEventListener("DOMContentLoaded", async ()=>{
    overlay.removeAttribute("disabled");
    // await loadAudio();
    setMuted(true);
    out.textContent = "script loaded";
    overlay.setAttribute("disabled", "");
});