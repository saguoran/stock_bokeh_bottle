% rebase('_base.tpl', title=t('ping_pong'))
<header>
  <div class="top-bar">
  % include('_lang', back='ping_pong')
  <form method="post" action="/logout">
    <span class="who">{{user['name']}}</span>
    <button class="logout btn">{{t('logout')}}</button>
  </form>
  </div>
  <h1 class="sr-only">{{t('ping_pong')}}</h1>
</header>
<section>
<pre id="pad">Press any button on the Joy-Con...</pre>

<label for="opponent-select">opponent: {{user['name']}} VS </label>

<select class="btn xl-padding" id="opponent-select" name="opponent">
%   for opp in users:
  <option  value="{{opp['name']}}" data-id="{{opp['id']}}" data-email="{{opp['email']}}">{{opp['name']}}</option>
% end
</select>
</section>

<section class="m-margin">

<label for="announcer-select">Announcer:</label>

<select  class='btn xl-padding' id="announcer-select" name="announcer">
  <option value="James" selected>James</option>
  <option value="Mochiko">Mochiko</option>
  <option value="">No Announcer</option>
</select>
</section>
<section>
<h1> Game Window </h1>
<div id="control_panel">
    <button id="excharge_serve" class="btn l-padding m-margin">Excharge Serve</button>
    <button id="undo_btn" class="btn l-padding m-margin">Undo</button>
    <button id="start_btn" class="btn l-padding m-margin">Start Game</button>
</div>
<div id="game_frame" class="select_disabled">
    <div id="game_window">
        <div id="game_announcement">GAME POINT</div>
        <div id="p1" class="player_card">
            <div class="player">{{user['name']}}</div>
            <div class="score"></div>
        </div>
        <div id="p2" class="player_card">
            <div class="player">{{users[0]['name']}}</div>
            <div class="score"></div>
        </div>
    </div>
    <div id="sever_marker"></div>
    <div id="start_btn_overlay" >
        <p class="">Ready!!!</p>
    </div>
</div>
</section>
<section>
<pre>
JOY-CON (L) KEY MAP  -  iPhone,

                  [-] 9  undo

      [14]
  [13]    [12]                    [SL] 4
      [15]

      [1]
  [0]     [3]                     [SR] 5
      [2]


ACTION                BUTTON
--------------------  ------
Player 1 gains point  0
Player 2 gains point  3
Start game            2
Exchange serve        1
Undo                  9  (-)

NOT USED
--------------------  ------
D-pad: up 14, down 15, left 13, right 12
Side buttons: SL 4, SR 5
</pre>
</section>
<script type="module" src="/static/web_audio_setup.js"></script>
<script type="module" src="/static/ping_pong.js" defer></script>

