<!doctype html>
<html lang="{{'zh-CN' if lang == 'zh' else lang}}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>Recicle</title>
  <link rel="stylesheet" href="/static/recicle.css">
</head>
<body>
<header>
  <div class="top-bar">
  % include('_lang', back='recicle')
  <form method="post" action="/logout">
    <span class="who">{{user['name']}}</span>
    <button class="logout">{{t('logout')}}</button>
  </form>
  </div>
  
  <h1 class="sr-only">{{t('heading')}}</h1>
</header>

    <div id="content" data-save-failed="{{t('save_failed')}}">
    % include('_content', events=events, days=days)
  </div>

  <a href="#buttons" id="jump" class="jump" aria-label="{{t('jump')}}">↓</a>
  
<div id="overlay" disabled>LOADING</div>
  <script src="/static/app.js" defer></script>
</body>
</html>