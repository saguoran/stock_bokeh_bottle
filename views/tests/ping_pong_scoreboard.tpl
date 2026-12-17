<!doctype html>
<html lang="en">

<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>乒乓</title>
    <link rel="stylesheet" href="/static/_tests/recicle.css">
</head>

<body>
<div id="game_frame" class="select_disabled">
    <div id="game_container">
        <div id="game_controls">
             <div id="game_announcement">
                <strong></strong>
                </div>
                <div id="control_panel">
                    <select class='btn l-padding' id="announcer-select" name="announcer">
                        <option value="" selected>No Announcer</option>
                        <option value="James">James</option>
                        <option value="Mochiko">Mochiko</option>
                    </select>
                    <button id="excharge_serve" class="btn l-padding">Swap Serve</button>
                    <button id="undo_btn" class="btn l-padding">Undo</button>
                    <button id="start_btn" class="btn l-padding">Start</button>
                </div>
        </div>
        <div id="game_window">
            <div id="p1" role="button" tabindex="21" class="player_card">
                <div class="player">P1</div>
                <div class="score"><strong>0</strong></div>
            </div>
            <div id="p2" role="button" tabindex="22" class="player_card">
                <div class="player">P2</div>
                <div class="score"><strong>0</strong></div>
            </div>
        </div>
    </div>
    <pre>Loading Audio...</pre>
</div>

    <script type="module" src="/static/_tests/web_audio_setup.js"></script>
    <script type="module" src="/static/_tests/ping_pong.js" defer></script>
</body>

</html>