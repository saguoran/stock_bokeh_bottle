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

% include('_overlay.tpl')
<script src="/static/app.js" defer></script>
</body>
</html>