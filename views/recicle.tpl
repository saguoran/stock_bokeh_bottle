<!doctype html>
<html lang="{{'zh-CN' if lang == 'zh' else lang}}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Recicle</title>
  <link rel="stylesheet" href="/static/recicle.css">
</head>
<body>
% include('_lang', back='recicle')
  <header class="bar">
    <h1>{{t('heading')}}</h1>
    <form method="post" action="/logout">
      <span>{{user['name']}}</span>
      <button class="logout">{{t('logout')}}</button>
    </form>
  </header>

  <div id="content" data-save-failed="{{t('save_failed')}}">
    % include('_content', events=events, pins=pins)
  </div>

  <script src="/static/app.js" defer></script>
</body>
</html>