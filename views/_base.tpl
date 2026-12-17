<!doctype html>
<html lang="{{'zh-CN' if lang == 'zh' else lang}}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{{title or 'No title'}}</title>
  <link rel="stylesheet" href="/static/recicle.css">
</head>
<body>
  {{!base}}

<a href="#footer" id="jump" class="jump" aria-label="{{t('jump')}}">↓</a>
<footer>
  <button style="min-width:120px;" class='btn btn-2' onclick="window.location.reload()">{{t('refresh')}}</button>
  <a style="min-width:120px;" id='ping_pong_link' class="btn"  href="/ping_pong">{{t('ping_pong')}}</a>
  <a style="min-width:120px;" id='recicle_link' class="btn"  href="/recicle">{{t('events')}}</a>
</footer>
% include('_overlay.tpl')
<script src="/static/app.js"></script>
</body>
</html>